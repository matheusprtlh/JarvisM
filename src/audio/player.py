from playsound3 import playsound


class AudioPlayer:
    def play(self, path: str) -> None:
        playsound(path)
