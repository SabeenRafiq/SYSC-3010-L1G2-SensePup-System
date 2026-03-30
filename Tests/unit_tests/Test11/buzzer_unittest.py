import time
from gpiozero import Buzzer

def test_buzzer_sounds_and_stops():
    buzzer = Buzzer(26, active_high=False)

    try:
        
        buzzer.on()
        time.sleep(3.0)
        assert buzzer.value == 1


    finally:
        buzzer.off()
        buzzer.close()