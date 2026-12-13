# Telluride LQ2 Dev — naming changes

**Telluride LQ2 Dev** identifies this independent experimental build for the 2027
Kia Telluride Hybrid. It is not an official release of openpilot or sunnypilot.
The inventory below is relative to `lq2-lx3` at `935e5fb6`. The name change
does not establish compliance with [upstream safety requirements](SAFETY.md#forks-of-openpilot)
or validate the [Telluride safety changes](telluride-safety-changes.md).

## What changed

| Location | Previous presentation → new presentation |
| --- | --- |
| `README.md` | Upstream banner, introduction and official installation/support guidance → fork name, scope, experimental status, attribution, license acknowledgments and links to fork documentation. |
| `docs/telluride-hybrid.md` | Generic stock-ACC fork title and “Enable sunnypilot” → named guide and “Enable Telluride LQ2 Dev”. |
| `openpilot/system/ui/spinner.py` | Static sunnypilot logo → two-line build name inside the existing progress ring. |
| `openpilot/sunnypilot/sunnylink/settings_ui_src/pages/{toggles,cruise,steering,developer,vehicle}.yaml` and generated `settings_ui.json` | “Enable sunnypilot” → “Enable Telluride LQ2 Dev”; advanced controls use the build name. Generic descriptions use “the system”. The upstream alpha feature name, warnings and baseline comparisons remain. |
| `openpilot/system/ui/mici_setup.py`, `openpilot/system/manager/build.py` | “Incompatible sunnypilot version” → “Incompatible software version” for arbitrary downloads; “openpilot failed to build” → “Telluride LQ2 Dev failed to build”. |
| `openpilot/selfdrive/selfdrived/alerts_offroad.json` | Update checks, vehicle recognition and mount-change messages identify this build instead of sunnypilot. Removed the upstream forum referral for an unrecognized car. Excessive actuation alerts direct users to the fork maintainer instead of asking them to post a device ID upstream. |
| `openpilot/selfdrive/selfdrived/events.py`, `openpilot/sunnypilot/selfdrive/selfdrived/{events,events_base}.py` | “openpilot Canceled”, “openpilot Unavailable”, “openpilot will disengage” and “openpilot steering paused” → “Assist Canceled”, “Assist Unavailable”, “Assist will disengage” and “Steering assist paused”. Short labels keep the action prominent. Only alert text changed. |

### Device screens and translations

Paths below are relative to `openpilot/selfdrive/ui/`. Both layouts use the
same build name; some compact prompts wrap it across two lines.

| Files | Change |
| --- | --- |
| `mici/layouts/home.py`, `sunnypilot/mici/layouts/home.py`, `layouts/home.py`, `sunnypilot/layouts/home.py` | Replace openpilot and sunnypilot wordmarks with Telluride LQ2 Dev. Reduce the comma four title sizes to fit. |
| `mici/layouts/onboarding.py`, `layouts/onboarding.py` | Rename the welcome, introduction, cabin-camera explanation and decline/uninstall prompt. Keep the upstream terms separate. |
| `mici/layouts/settings/{driving,software,initial_cruise_speed,firehose}.py`, `mici/layouts/settings/device/device_layout.py` | Rename enable, driver monitoring, uninstall, cruise, data upload and calibration text. |
| `mici/layouts/offroad_alerts.py`, `mici/onroad/augmented_road_view.py`, `onroad/alert_renderer.py` | Rename update-ready, starting, startup failure and unavailable messages. |
| `sunnypilot/mici/onroad/hud_renderer.py` | “COMMA STEERING” → “LQ2 STEERING”. Same relay evidence and alert priority; this does not change when the indicator appears. |
| `layouts/settings/{toggles,device,firehose}.py` | Rename enable, monitoring, restart, training, calibration and upload descriptions. The enable description identifies Kia as the cruise controller, as does Sunnylink. |
| `layouts/training_guide.py` | Rename training headings and descriptions. Mark the examples as generic rather than attributing upstream speed control or automatic braking to this fork. Explain that braking can cancel cruise without canceling steering and that the display alone does not confirm steering response. |
| `translations/app.pot`, `translations/app_*.po` | Update the template and 13 catalogs, merge the two identical welcome keys, preserve available translations and update Ukrainian shutdown/restart prompts. Untranslated entries still use the English fallback. |

## What intentionally keeps its name

- Upstream projects, license and copyright notices, terms, service names,
  sponsorship links, and the option to install official openpilot are not the
  name of this fork. Their attribution and destinations remain distinct.
- Import paths, `OpenpilotEnabledToggle`, other stored keys, protocol fields,
  `/data/openpilot`, launch scripts, repository URLs and the `opendbc_repo`
  pin remain unchanged. Renaming these could break updates or saved settings.
- The installer source uses generic progress text. The hosted installer,
  GitHub repository `adkramer/openpilot`, branch `lq2-lx3` and separate `kia`
  Dashcam Mode build are unchanged. Local edits do not update an installed
  device or the published branch.

## Home screen and screensaver follow-up

- `openpilot/selfdrive/ui/mici/layouts/home.py`: add top padding to the home
  wordmark and position the version row below the measured title height.
- `openpilot/system/ui/sunnypilot/widgets/screen_saver.py`: replace the moving
  sunnypilot wordmark with Telluride LQ2 Dev and size it for both display layouts.
