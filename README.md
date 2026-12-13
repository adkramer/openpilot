# Telluride LQ2 Dev

An independent development fork for the **2027 Kia Telluride Hybrid (LQ2)** on comma four.
Based on [Aron's Palisade port](https://github.com/aron613/sunnypilot/tree/palisade-lx3-hda2),
[sunnypilot](https://github.com/sunnypilot/sunnypilot), and [comma.ai's openpilot](https://github.com/commaai/openpilot).
This is not an official release of any of those projects.

**Experimental, not validated for road use.** This fork changes Panda safety code.
The `lq2-lx3` branch uses a Palisade steering model as a proxy, not a measured
Telluride safety limit. Recorded-drive replay is not vehicle validation.

- [Development guide and read-only rollback](docs/telluride-hybrid.md)
- [Safety changes and rationale](docs/telluride-safety-changes.md)
- [Naming changes and retained upstream references](docs/telluride-naming.md)
- [Upstream fork safety requirements](docs/SAFETY.md#forks-of-openpilot)

## Installation and support

`lq2-lx3` identifies the Telluride LQ2 Dev experiment. `kia` is the separate
read-only Dashcam Mode branch. Report issues with this fork to its maintainer,
not upstream. [Upstream documentation](https://docs.sunnypilot.ai/) describes
sunnypilot, not the changes in this build.

## 📊 User Data

By default, Telluride LQ2 Dev uploads driving data to comma servers. You can also access your data through [comma connect](https://connect.comma.ai/).

You can disable data collection.

Telluride LQ2 Dev logs the road-facing camera, CAN, GPS, IMU, magnetometer, thermal sensors, crashes, and operating system logs.
The driver-facing camera and microphone are only logged if you explicitly opt-in in settings.

By using this software, you understand that use of this software or its related services will generate certain types of user data, which may be logged and stored at the sole discretion of comma. By accepting this agreement, you grant an irrevocable, perpetual, worldwide right to comma for the use of this data.

## Licensing

See [LICENSE](LICENSE) and [LICENSE.md](LICENSE.md) for the upstream licenses and conditions.

This software is licensed under a custom license requiring permission for use.

This project uses software from Haibin Wen and SUNNYPILOT LLC and is licensed under a custom license requiring permission for use.

The original openpilot license notice, including comma.ai’s indemnification and alpha software disclaimer, is reproduced below as required:

> openpilot is released under the MIT license. Some parts of the software are released under other licenses as specified.
>
> Any user of this software shall indemnify and hold harmless Comma.ai, Inc. and its directors, officers, employees, agents, stockholders, affiliates, subcontractors and customers from and against all allegations, claims, actions, suits, demands, damages, liabilities, obligations, losses, settlements, judgments, costs and expenses (including without limitation attorneys’ fees and costs) which arise out of, relate to or result from any use of this software by user.
>
> **THIS IS ALPHA QUALITY SOFTWARE FOR RESEARCH PURPOSES ONLY. THIS IS NOT A PRODUCT.
> YOU ARE RESPONSIBLE FOR COMPLYING WITH LOCAL LAWS AND REGULATIONS.
> NO WARRANTY EXPRESSED OR IMPLIED.**

## Support upstream sunnypilot

[GitHub Sponsors](https://github.com/sponsors/sunnyhaibin) and
[PayPal](https://paypal.me/sunnyhaibin0850) support the upstream project, not this fork.
