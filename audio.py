import math
import random
import struct

import pygame


class AudioManager:
    SAMPLE_RATE = 22050

    def __init__(self):
        self.enabled = False
        self.master_volume = 0.75
        self.ambience_volume = 0.45

        # Sound effects
        self.ambience = None
        self.gunshot = None
        self.growl = None
        self.boss_growl = None
        self.damage = None
        self.pickup = None
        self.attack = None
        self.death = None
        self.victory = None
        self.radio = None
        self.creak = None
        self.scream = None
        self.heartbeat = None

        # Audio channels
        self.ambience_channel = None
        self.horror_channel = None

        self.last_horror_sound = 0
        self.horror_interval = 12000

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=self.SAMPLE_RATE,
                    size=-16,
                    channels=1,
                    buffer=1024
                )

            pygame.mixer.set_num_channels(24)

            self.enabled = True
            self.create_sounds()

            self.ambience_channel = pygame.mixer.Channel(0)
            self.horror_channel = pygame.mixer.Channel(1)

        except pygame.error as error:
            print("Audio system could not initialize:", error)
            self.enabled = False

    # -----------------------------------------
    # PROCEDURAL SOUND GENERATOR
    # -----------------------------------------

    def generate_sound(
        self,
        duration,
        frequency,
        volume=0.5,
        variation=0,
        sound_type="normal"
    ):
        sample_count = int(self.SAMPLE_RATE * duration)
        audio_data = bytearray()

        phase = 0
        previous_noise = 0

        for i in range(sample_count):
            t = i / self.SAMPLE_RATE
            progress = i / sample_count
            noise = random.uniform(-1, 1)

            if sound_type == "ambience":
                modulation = (
                    math.sin(2 * math.pi * 0.12 * t) * 0.5
                    + math.sin(2 * math.pi * 0.07 * t) * 0.3
                )

                freq = frequency + modulation * 8
                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                drone = math.sin(phase) * 0.55
                low_drone = math.sin(phase * 0.5) * 0.3
                wind = noise * 0.12

                sample = drone + low_drone + wind
                envelope = 0.8

            elif sound_type == "gunshot":
                envelope = math.exp(-progress * 10)
                freq = frequency * (1 - progress * 0.75)

                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                impact = math.sin(phase)
                noise_part = noise * 0.9

                sample = (
                    impact * 0.65 + noise_part * 0.75
                ) * envelope

            elif sound_type in ("growl", "boss"):
                envelope = min(1, progress * 12)
                envelope *= max(0, 1 - progress * 0.8)

                modulation = math.sin(
                    2 * math.pi * 3.5 * t
                ) * 18

                freq = frequency + modulation
                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                deep = math.sin(phase)
                rough = math.sin(phase * 1.48)

                sample = (
                    deep * 0.7
                    + rough * 0.25
                    + noise * 0.35
                ) * envelope

                if sound_type == "boss":
                    sample *= 1.4

            elif sound_type == "damage":
                envelope = max(0, 1 - progress)
                freq = frequency * (1 - progress * 0.65)

                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                sample = (
                    math.sin(phase) * 0.8
                    + noise * 0.25
                ) * envelope

            elif sound_type == "pickup":
                envelope = max(0, 1 - progress)
                freq = frequency + progress * 350

                phase += 2 * math.pi * freq / self.SAMPLE_RATE
                sample = math.sin(phase) * envelope

            elif sound_type == "radio":
                envelope = 0.8
                static = noise * 0.8

                signal = math.sin(
                    2 * math.pi * frequency * t
                ) * 0.2

                sample = static + signal

            elif sound_type == "attack":
                envelope = max(0, 1 - progress)
                freq = frequency * (1 - progress * 0.7)

                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                sample = (
                    math.sin(phase) * 0.5
                    + noise * 0.7
                ) * envelope

            elif sound_type == "death":
                envelope = max(0, 1 - progress)
                freq = frequency * (1 - progress * 0.85)

                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                sample = (
                    math.sin(phase) * 0.65
                    + noise * 0.5
                ) * envelope

            elif sound_type == "heartbeat":
                beat = abs(math.sin(2 * math.pi * 1.1 * t))
                envelope = math.exp(-progress * 0.5)

                sample = math.sin(
                    2 * math.pi * frequency * t
                ) * beat * envelope

            elif sound_type == "creak":
                envelope = math.sin(math.pi * progress)
                freq = frequency + math.sin(t * 8) * 25

                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                sample = (
                    math.sin(phase) * 0.7
                    + noise * 0.3
                ) * envelope

            elif sound_type == "scream":
                envelope = math.sin(math.pi * progress)
                freq = frequency + math.sin(t * 5) * 100

                phase += 2 * math.pi * freq / self.SAMPLE_RATE

                sample = (
                    math.sin(phase) * 0.7
                    + noise * 0.25
                ) * envelope

            else:
                envelope = 1

                phase += (
                    2 * math.pi * frequency
                    / self.SAMPLE_RATE
                )

                sample = math.sin(phase)

            # Smooth fade at the beginning and end.
            fade_in = min(1, progress * 15)
            fade_out = min(1, (1 - progress) * 15)

            sample *= fade_in * fade_out * envelope
            sample *= volume
            sample = max(-1, min(1, sample))

            value = int(sample * 32767)
            audio_data.extend(struct.pack("<h", value))

        return pygame.mixer.Sound(buffer=bytes(audio_data))

    # -----------------------------------------
    # CREATE ALL HORROR SOUNDS
    # -----------------------------------------

    def create_sounds(self):
        if not self.enabled:
            return

        print("Generating horror sound effects...")

        self.ambience = self.generate_sound(
            10, 42, 0.35, sound_type="ambience"
        )

        self.gunshot = self.generate_sound(
            0.35, 110, 0.85, sound_type="gunshot"
        )

        self.growl = self.generate_sound(
            1.4, 65, 0.65, sound_type="growl"
        )

        self.boss_growl = self.generate_sound(
            2.2, 38, 0.9, sound_type="boss"
        )

        self.damage = self.generate_sound(
            0.55, 75, 0.8, sound_type="damage"
        )

        self.pickup = self.generate_sound(
            0.25, 450, 0.35, sound_type="pickup"
        )

        self.attack = self.generate_sound(
            0.4, 55, 0.7, sound_type="attack"
        )

        self.death = self.generate_sound(
            1.0, 45, 0.75, sound_type="death"
        )

        self.victory = self.generate_sound(
            2.0, 120, 0.5, sound_type="normal"
        )

        self.radio = self.generate_sound(
            1.8, 900, 0.45, sound_type="radio"
        )

        self.creak = self.generate_sound(
            2.0, 180, 0.55, sound_type="creak"
        )

        self.scream = self.generate_sound(
            1.8, 450, 0.55, sound_type="scream"
        )

        self.heartbeat = self.generate_sound(
            2.0, 48, 0.6, sound_type="heartbeat"
        )

        print("Horror audio generated successfully.")

    # -----------------------------------------
    # BACKGROUND HORROR AMBIENCE
    # -----------------------------------------

    def start_ambience(self):
        if not self.enabled or not self.ambience:
            return

        if self.ambience_channel:
            self.ambience_channel.set_volume(
                self.ambience_volume * self.master_volume
            )

            self.ambience_channel.play(
                self.ambience,
                loops=-1
            )

    def stop_ambience(self):
        if self.ambience_channel:
            self.ambience_channel.fadeout(1000)

    # -----------------------------------------
    # RANDOM HORROR SOUNDS
    # -----------------------------------------

    def update(self):
        if not self.enabled:
            return

        now = pygame.time.get_ticks()

        if now - self.last_horror_sound < self.horror_interval:
            return

        self.last_horror_sound = now

        # Random interval between distant horror sounds.
        self.horror_interval = random.randint(12000, 26000)

        sounds = [
            self.creak,
            self.scream,
            self.growl,
            self.radio
        ]

        sound = random.choice(sounds)

        if sound and self.horror_channel:
            self.horror_channel.set_volume(
                random.uniform(0.2, 0.55) * self.master_volume
            )

            self.horror_channel.play(sound)

    # -----------------------------------------
    # COMBAT SOUNDS
    # -----------------------------------------

    def play_gunshot(self):
        if self.enabled and self.gunshot:
            self.gunshot.set_volume(self.master_volume)
            self.gunshot.play()

    def play_growl(self):
        if self.enabled and self.growl:
            self.growl.set_volume(self.master_volume)
            self.growl.play()

    def play_boss_growl(self):
        if self.enabled and self.boss_growl:
            self.boss_growl.set_volume(self.master_volume)
            self.boss_growl.play()

    def play_damage(self):
        if self.enabled and self.damage:
            self.damage.set_volume(self.master_volume)
            self.damage.play()

    def play_attack(self):
        if self.enabled and self.attack:
            self.attack.set_volume(self.master_volume)
            self.attack.play()

    def play_death(self):
        if self.enabled and self.death:
            self.death.set_volume(self.master_volume)
            self.death.play()

    # -----------------------------------------
    # MISSION SOUNDS
    # -----------------------------------------

    def play_pickup(self):
        if self.enabled and self.pickup:
            self.pickup.set_volume(self.master_volume)
            self.pickup.play()

    def play_radio(self):
        if self.enabled and self.radio:
            self.radio.set_volume(self.master_volume)
            self.radio.play()

    def play_victory(self):
        if self.enabled and self.victory:
            self.victory.set_volume(self.master_volume)
            self.victory.play()

    def play_heartbeat(self):
        if self.enabled and self.heartbeat:
            self.heartbeat.set_volume(self.master_volume)
            self.heartbeat.play()

    # -----------------------------------------
    # VOLUME CONTROLS
    # -----------------------------------------

    def set_ambience_volume(self, volume):
        self.ambience_volume = max(0, min(1, volume))

        if self.ambience_channel:
            self.ambience_channel.set_volume(
                self.ambience_volume * self.master_volume
            )

    def set_master_volume(self, volume):
        self.master_volume = max(0, min(1, volume))

    # -----------------------------------------
    # SHUTDOWN
    # -----------------------------------------

    def shutdown(self):
        if not self.enabled:
            return

        if self.ambience_channel:
            self.ambience_channel.stop()

        if self.horror_channel:
            self.horror_channel.stop()