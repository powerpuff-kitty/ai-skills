# macOS delivery

Use the application's accepted deployment targets and current Apple documentation.
Keep SwiftUI/AppKit behavior, native dependencies, signing and distribution separate.

## Lifecycle and ownership

Identify whether the app is a normal windowed app, menu-bar utility, agent or helper.
Exercise launch, reopen, closing the last window, termination, sleep/wake, user-session
changes and updates. Closing a panel must not accidentally stop accepted background
work; hiding a window must not silently authorize continued capture. Give every task,
observer, process, audio tap and temporary file an owner and cancellation path.

Map permissions to capabilities and actual OS versions. Test denied and revoked access
as well as success. A preflight result is not a request, user consent, successful
capture or proof that a helper inherited the correct entitlement. Keep transient
captions and durable recordings separate; restore saved intent without automatically
restarting an operation that requires a fresh user action.

## Native libraries and packaging

Record app, helper, library and model identities. Verify architecture slices, loader
paths, ABI/version compatibility, resource location and clean-machine startup. A
library that loads in a development checkout may fail inside a signed bundle. Compare
Intel and Apple Silicon only on tested hardware; compilation alone proves neither
performance nor hardware availability. Do not copy developer caches or credentials
into a distributable bundle.

Use the project's signed-distribution workflow when publication is authorized.
Verify the actual artifact's signatures, entitlements and notarization result using
current Apple tools. A locally signed build is not a notarized or store-distributed
release. Preserve the previous working build and user settings for recovery.

## Worked scenarios

- A caption app has one microphone source and one system-audio source. Stop must
  detach both, ignore late decoder callbacks and clear ephemeral captions according
  to the accepted policy. Reopening its menu cannot create a second capture graph.
- A menu-bar project monitor retains its project selection across relaunch. Sleep
  suspends polling; wake refreshes once with a new run identity. A canceled earlier
  response cannot overwrite the refreshed state. No microphone permission is needed.

Use the [device matrix](../assets/device-matrix.csv). Report source/unit, build,
simulator, physical hardware and distribution observations separately. Linux-only
review cannot close macOS lifecycle, audio, accessibility or notarization checks.

Primary starting points: [Apple app lifecycle](https://developer.apple.com/documentation/swiftui/app),
[App Sandbox](https://developer.apple.com/documentation/security/app-sandbox),
[notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution).
Project pattern: [Hioru's qualification boundaries](https://github.com/powerpuff-kitty/hioru/blob/f4ef0b5710ab98ceae7f9cc28fca20070e374132/README.md).
Consult current primary docs before issuing version-specific commands.
