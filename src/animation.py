from dataclasses import dataclass


@dataclass
class Animation:
    frames: list
    fps: int = 8

    def frame_at(self, time_ms: int):
        if not self.frames:
            return None
        index = int((time_ms / 1000.0) * self.fps) % len(self.frames)
        return self.frames[index]
