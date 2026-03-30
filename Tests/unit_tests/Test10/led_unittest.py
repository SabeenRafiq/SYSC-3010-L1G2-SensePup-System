import time
from gpiozero import LED


def test_led_turns_on_and_off():
    led = LED(13)

    try:
        # Start from known state
        led.off()
        time.sleep(0.2)
        assert led.is_lit is False

        # Turn LED on
        led.on()
        time.sleep(2.0)
        assert led.is_lit is True

        # Turn LED off
        led.off()
        time.sleep(0.2)
        assert led.is_lit is False
        
        # Turn LED on
        led.on()
        time.sleep(1.0)
        assert led.is_lit is True


    finally:
        led.off()
        led.close()
        

