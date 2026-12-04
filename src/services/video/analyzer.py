import cv2
import numpy as np
import mediapipe as mp


class VideoAnalyzer:
    """
    Анализ техники упражнения по видео через MediaPipe Pose.

    Поддерживаемые упражнения: squat (присед), deadlift (становая), bench (жим лёжа).
    У каждого свой ведущий сустав и свои пороги фазы — см. EXERCISES ниже.

    Ключевые возможности:
      1. Оба сустава (лево/право) -> реальная симметрия, а не хардкод.
      2. Счётчик повторов через гистерезис по ведущему углу.
      3. Разбор каждого повтора отдельно.
      4. depth_confidence — честная оценка, можно ли верить глубине с этого
         ракурса (та же логика, по которой liveness отличает живое от плоского:
         мало разброса по z -> сигналу не доверяем).
      5. score (0..100) — агрегированная оценка для сохранения и прогресса.

    Контракт: await analyze_exercise(video_path, exercise="squat") -> dict.
    exercise необязателен (по умолчанию squat) — старые вызовы не ломаются.
    """

    # Конфиг по упражнениям.
    #   lead      — какой угол ведёт фазу движения (по нему считаем повторы)
    #   down/up   — пороги гистерезиса: ушли ниже down -> фаза "вниз",
    #               вернулись выше up -> повтор закрыт
    #   good      — критерий хорошей амплитуды (глубина/локаут) по ведущему углу
    #   better    — "<" значит меньший угол лучше (присед/жим: глубже=меньше),
    #               ">" значит больший лучше (становая: локаут=разгибание к 180)
    #   zone      — "legs" или "arms": какие точки проверяем на доверие к глубине
    EXERCISES = {
        "squat": {
            "lead": "knee", "down": 100.0, "up": 160.0,
            "good": 90.0, "better": "<", "zone": "legs",
            "label": "приседания",
        },
        "deadlift": {
            "lead": "hip", "down": 120.0, "up": 165.0,
            "good": 160.0, "better": ">", "zone": "legs",
            "label": "становая тяга",
        },
        "bench": {
            "lead": "elbow", "down": 100.0, "up": 155.0,
            "good": 90.0, "better": "<", "zone": "arms",
            "label": "жим лёжа",
        },
    }

    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    async def analyze_exercise(self, video_path: str, exercise: str = "squat") -> dict:
        """Анализ техники. exercise: squat | deadlift | bench."""
        cfg = self.EXERCISES.get(exercise, self.EXERCISES["squat"])

        video = cv2.VideoCapture(video_path)
        per_frame = []
        while video.isOpened():
            success, frame = video.read()
            if not success:
                break
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.pose.process(frame_rgb)
            if results.pose_landmarks:
                per_frame.append(self._extract_metrics(results.pose_landmarks))
        video.release()

        if not per_frame:
            return {"error": "Поза не распознана. Проверьте, что в кадре всё тело и хватает света.",
                    "score": 0}

        return self._analyze_technique(per_frame, cfg)

    # ----------------------- извлечение метрик из кадра -----------------------

    def _extract_metrics(self, landmarks) -> dict:
        """Снимаем углы всех нужных суставов (обе стороны) + сигналы глубины."""
        lm = landmarks.landmark
        P = self.mp_pose.PoseLandmark

        m = {
            "left_knee":  self._angle_3pt(lm, P.LEFT_HIP, P.LEFT_KNEE, P.LEFT_ANKLE),
            "right_knee": self._angle_3pt(lm, P.RIGHT_HIP, P.RIGHT_KNEE, P.RIGHT_ANKLE),
            "left_hip":   self._angle_3pt(lm, P.LEFT_SHOULDER, P.LEFT_HIP, P.LEFT_KNEE),
            "right_hip":  self._angle_3pt(lm, P.RIGHT_SHOULDER, P.RIGHT_HIP, P.RIGHT_KNEE),
            "left_elbow":  self._angle_3pt(lm, P.LEFT_SHOULDER, P.LEFT_ELBOW, P.LEFT_WRIST),
            "right_elbow": self._angle_3pt(lm, P.RIGHT_SHOULDER, P.RIGHT_ELBOW, P.RIGHT_WRIST),
        }

        # Сигналы доверия к глубине для ног и для рук отдельно.
        legs = [P.LEFT_HIP, P.LEFT_KNEE, P.LEFT_ANKLE, P.RIGHT_HIP, P.RIGHT_KNEE, P.RIGHT_ANKLE]
        arms = [P.LEFT_SHOULDER, P.LEFT_ELBOW, P.LEFT_WRIST, P.RIGHT_SHOULDER, P.RIGHT_ELBOW, P.RIGHT_WRIST]
        m["legs_min_vis"] = float(np.min([lm[p].visibility for p in legs]))
        m["legs_z_spread"] = float(np.std([lm[p].z for p in legs]))
        m["arms_min_vis"] = float(np.min([lm[p].visibility for p in arms]))
        m["arms_z_spread"] = float(np.std([lm[p].z for p in arms]))
        return m

    def _angle_3pt(self, lm, a, b, c) -> float:
        a = np.array([lm[a].x, lm[a].y])
        b = np.array([lm[b].x, lm[b].y])
        c = np.array([lm[c].x, lm[c].y])
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        if angle > 180.0:
            angle = 360.0 - angle
        return float(angle)

    def _lead_series(self, frames: list, lead: str) -> list:
        """Усреднённый по сторонам ведущий угол на каждый кадр."""
        return [(f["left_" + lead] + f["right_" + lead]) / 2.0 for f in frames]

    # ----------------------- счётчик повторов -----------------------

    def _count_reps(self, series: list, down: float, up: float) -> list:
        """Повтор = угол ушёл ниже down и вернулся выше up. Гистерезис от дребезга."""
        reps, in_rep, start = [], False, 0
        for i, angle in enumerate(series):
            if not in_rep and angle < down:
                in_rep, start = True, i
            elif in_rep and angle > up:
                in_rep = False
                reps.append((start, i))
        return reps

    # ----------------------- итоговый анализ -----------------------

    def _is_good(self, angle: float, cfg: dict) -> bool:
        return angle < cfg["good"] if cfg["better"] == "<" else angle > cfg["good"]

    def _score(self, rep_reports: list, stability: str, depth_reliable: bool) -> int:
        """
        Числовая оценка 0..100 для сохранения/прогресса.
        Складывается из доли технично выполненных повторов,
        симметрии, стабильности и доверия к измерению.
        """
        if not rep_reports:
            return 0
        good_amp = sum(1 for r in rep_reports if r["amplitude"] == "good") / len(rep_reports)
        good_sym = sum(1 for r in rep_reports if r["symmetry"] == "good") / len(rep_reports)
        score = 50 * good_amp + 30 * good_sym
        score += 15 if stability == "good" else 0
        score += 5 if depth_reliable else 0
        return int(round(min(100.0, score)))

    def _analyze_technique(self, frames: list, cfg: dict) -> dict:
        lead = cfg["lead"]
        series = self._lead_series(frames, lead)
        reps = self._count_reps(series, cfg["down"], cfg["up"])

        # Доверие к глубине — по нужной зоне (ноги для приседа/становой, руки для жима).
        zone = cfg["zone"]
        min_vis = np.mean([f[f"{zone}_min_vis"] for f in frames])
        z_spread = np.mean([f[f"{zone}_z_spread"] for f in frames])
        depth_reliable = bool(min_vis > 0.6 and z_spread > 0.08)

        # На ведущую фазу: для "<" берём минимум угла (пик амплитуды внизу),
        # для ">" — максимум (локаут вверху).
        pick = min if cfg["better"] == "<" else max

        rep_reports = []
        for idx, (s, e) in enumerate(reps, start=1):
            window = frames[s:e + 1]
            l_peak = pick(f["left_" + lead] for f in window)
            r_peak = pick(f["right_" + lead] for f in window)
            peak = pick([l_peak, r_peak])
            gap = abs(l_peak - r_peak)
            rep_reports.append({
                "rep": idx,
                "amplitude": "good" if self._is_good(peak, cfg) else "insufficient",
                "lead_angle": round(peak, 1),
                "symmetry_gap_deg": round(gap, 1),
                "symmetry": "good" if gap < 10 else "needs improvement",
            })

        if rep_reports:
            avg_gap = float(np.mean([r["symmetry_gap_deg"] for r in rep_reports]))
            best = pick(r["lead_angle"] for r in rep_reports)
            stability = "good" if np.std(series) < 12 else "needs improvement"
        else:
            avg_gap, best, stability = 0.0, 0.0, "n/a"

        return {
            "exercise": cfg["label"],
            "reps_detected": len(reps),
            "amplitude": "good" if rep_reports and self._is_good(best, cfg) else "insufficient",
            "best_lead_angle": round(best, 1),
            "lead_joint": lead,
            "stability": stability,
            "symmetry": "good" if avg_gap < 10 else "needs improvement",
            "symmetry_gap_deg": round(avg_gap, 1),
            "per_rep": rep_reports,
            "depth_confidence": "ok" if depth_reliable else "low",
            "score": self._score(rep_reports, stability, depth_reliable),
            "note": (
                "Ракурс даёт уверенное измерение."
                if depth_reliable else
                "Съёмка с одного ракурса: оценке глубины/разворота верить нельзя. "
                "Нужен второй ракурс или стереопара."
            ),
        }
