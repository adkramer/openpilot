# Telluride LQ2 Dev — 2027 Kia Telluride Hybrid with comma four

**Development build: keep comma steering off for now.** The stock-ACC fork
showed excessive steering in a low-speed corner. The steering label is an
on-screen improvement; it does not fix the underlying steering behavior.
For stock driving, turn off **Settings → Driving → Enable Telluride LQ2 Dev** on
comma while parked and restart if prompted. The
[`kia` Dashcam Mode build](https://installer.comma.ai/adkramer/kia) is the
read-only rollback for this car.

This guide describes the intended operation of **Telluride LQ2 Dev** with
factory ACC once active testing resumes. It does not apply to the gas Telluride or
to the earlier `telluride-lq2-hybrid-dev` build, where stock cruise engagement
disables comma steering.

## Set up separate steering and cruise

- **Connection:** Use the original direct comma cable. A split USB-C setup
  dropped camera-side feedback on this vehicle.
- **On comma:** Configure these settings while parked. For an active test,
  use **Enable Telluride LQ2 Dev**. In
  [sunnylink's MADS settings](https://community.sunnypilot.ai/t/mads-settings/3686),
  set **Modular Assistive Driving System (MADS)** on, **Toggle with Main Cruise**
  off, and **Unified Engagement Mode** off if you want only the lane-assist
  button to request comma steering. Set **Steering Mode on Brake Pedal** to
  **Remain Active** if you want braking to cancel Kia cruise separately.
  The December 12 drive had both cruise-linked options on; the separate-button
  settings are the intended configuration and still need vehicle confirmation.
- **In the Kia:** Use the normal Kia cruise controls. Kia owns the speed
  target, following gap, acceleration and braking. Read the Kia cluster for
  cruise status. A lit HDA icon does not tell you who is steering.

## Controls and what to expect

| Control or display | Meaning on this fork |
| --- | --- |
| Short press of the steering-wheel [Lane Following Assist button](https://ownersmanual.kia.com/full_webhelp/LQ2AH/2027/en_US/topics/t00515.html) | Requests or cancels comma steering with the separate-button setup. A request does not guarantee steering starts. |
| Kia [Driving Assist button](https://ownersmanual.kia.com/full_webhelp/LQ2AH/2027/en_US/topics/t00601.html), speed switch and gap button | Turn Smart Cruise Control on, adjust or resume its set speed, and adjust the following gap. |
| Brake pedal or Kia [temporary cruise cancel](https://ownersmanual.kia.com/full_webhelp/LQ2AH/2027/en_US/topics/t00605.html) | Cancel factory cruise. With **Remain Active**, braking alone is not a request to turn off comma steering. Use the lane-assist button for a deliberate steering disengagement. |
| Driving Assist button, cruise main OFF | Can also disengage comma steering. Use the lane-assist button when you only want to toggle steering. |
| **LQ2 STEERING** on the comma display | The build with the label shows it when there is current evidence that the Kia is relaying the device's steering command. Alerts take priority over the label. If it goes away, steer the car yourself. |
| Green road overlay or Kia steering-wheel icon | Read these as separate displays. Neither confirms comma steering. |

If you need to correct the car's direction, steer immediately. Take over
promptly on a steering-unavailable alert. After a relay fault, keep steering
yourself; cruise cancellation, braking, or a green path does not restore
comma steering. The controller is designed to require a fresh lane-assist
press after feedback recovers; recovery has not yet been confirmed across all
transitions on the vehicle.
