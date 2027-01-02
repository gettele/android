# Android patch registry

This is the public, human-readable registry of tele changes whose design or implementation originates on Android rather than being a direct port of the desktop queue. The canonical machine-readable copy is [`ci/android-patches.json`](../ci/android-patches.json); keep both in sync.

The registry is curated, not exhaustive. It groups follow-up patches into logical changes rather than indexing every file in [`patches/android`](../patches/android). Absence from the registry does not imply a pure desktop port.

## Schema

The JSON file is an object with one top-level `entries` array; each array element is one logical entry.

| field | type | meaning |
|---|---|---|
| `id` | string | stable logical identifier (`A001`, `A002`, ...). IDs are never renumbered or reused; see [lifecycle](#lifecycle). |
| `title` | string | short public name of the logical change. |
| `type` | `original` \| `adaptation` | `original` means Android-only design and implementation with no desktop feature equivalent; `adaptation` means a substantial Android implementation or extension of a desktop feature. The value describes the entry as a whole. |
| `status` | `active` \| `removed` | `removed` is a tombstone: the entry stays in the registry so its ID cannot be reused. |
| `desktop` | array of strings | desktop feature titles this entry adapts or relates to. Titles are used instead of queue numbers because the desktop queue renumbers. The array is required and may be empty. An `original` entry may cite related desktop work, but the reference does not turn it into an adaptation; both current originals use an empty array. |
| `description` | string | concise scope and the split between ported feature and Android-native work. |
| `patches` | array of strings | exact filenames under `patches/android/`, including follow-ups and fixes that belong to the same logical change. Required; must be empty for a `removed` tombstone. |
| `reason` | string, optional for `active` | required on a `removed` tombstone; explains why the logical change was withdrawn. |

## Classification

- `original` is reserved for changes whose problem, design and implementation are Android-only. A non-empty `desktop` list may still explain related work, but no desktop feature is being adapted wholesale.
- `adaptation` covers Android-native reimplementation of a desktop feature, including substantial new UI, storage, JNI/NDK or platform integration. It does **not** claim the whole feature as an Android original.
- Desktop references are feature titles from the desktop queue, not queue positions. Numbers in old plans were unstable across renumbering, so they are deliberately not used here.
- Fixes and follow-ups are folded into the logical entry they serve. Small cross-cutting technical fixes that do not represent an original or adaptation are left to the maintainer and are outside this registry.
- Entry-level `type` describes the logical change as a whole. A group can contain Android-only fixes around a ported feature; the description says which part is native.

## Lifecycle

- **Allocation.** A new logical change gets the next free identifier after the current maximum numeric value (`max + 1`). Numbers below the maximum are never allocated, even if an entry was removed.
- **Never recycle.** A removed entry keeps its `id` forever. Deleting or reusing an ID would silently repoint external links, release notes and historical diffs.
- **Removal.** Withdraw a change by setting `status` to `removed`, keeping the `id` and `title`, adding a short `reason`, and setting `patches` to an empty array. Stable history lives in git, not in stale filename references; consumers must not require a removed tombstone to reference files that still exist.
- **Rebase and renames.** When a rebase renames a patch file or changes its content, update the filename in the existing entry. Do not allocate a new ID or a new entry for the renamed patch. `id` tracks the logical change, not the filename.
- **Many-to-many.** One entry may list many patches and one patch may legitimately belong to more than one logical entry. Consumers must not assume patch filenames are unique across entries. Cross-cutting UI follow-up 0336 belongs to A003, A006 and A008.
- **Grouping.** Add a genuinely independent logical change as a new entry; do not split or merge existing IDs merely to match a new patch layout. Follow-up fixes stay in the entry they serve.

## Entries

| id | title | type | status | patches |
|---|---|---|---|---|
| [A001](#a001) | Android build credentials and runtime skeleton | original | active | 2 |
| [A002](#a002) | Android packaging, branding and launcher icons | adaptation | active | 8 |
| [A003](#a003) | Native tele settings, navigation and search | adaptation | active | 19 |
| [A004](#a004) | Local names and aliases with shared native editors | adaptation | active | 3 |
| [A005](#a005) | Retained deleted messages, edit history and saved drafts | adaptation | active | 9 |
| [A006](#a006) | Public tele server, Argon2 and crash bridge | adaptation | active | 12 |
| [A007](#a007) | Android updater, release notes and local tele chat | adaptation | active | 7 |
| [A008](#a008) | Message shots and render pipeline | adaptation | active | 6 |
| [A009](#a009) | Notification center, presence and service notices | adaptation | active | 9 |
| [A010](#a010) | Diagnostics, MTProto tools and memory reports | adaptation | active | 7 |
| [A011](#a011) | Wallet engine Android integration | adaptation | active | 6 |
| [A012](#a012) | Android scripting host and native scripting UIs | adaptation | active | 23 |
| [A013](#a013) | Cross-cutting fork security boundaries | original | active | 3 |
| [A014](#a014) | Docked media composer | adaptation | active | 22 |
| [A015](#a015) | Round video recording controls | original | active | 3 |
| [A016](#a016) | Wide-screen folder sidebar | adaptation | active | 1 |
| [A017](#a017) | Photo shape padding | adaptation | active | 1 |
| [A018](#a018) | Per-media software volumes | adaptation | active | 1 |
| [A019](#a019) | Composer editing helpers | adaptation | active | 2 |
| [A020](#a020) | Chat picture editor | original | active | 1 |
| [A021](#a021) | Pin Saved Messages past the limit | original | active | 1 |
| [A022](#a022) | Material You themes and custom palettes | original | active | 1 |
| [A023](#a023) | Customizable bottom navigation bar | original | active | 2 |
| [A024](#a024) | Chat list keeps old dialogs | adaptation | active | 1 |
| [A025](#a025) | Desktop tele 29 parity | adaptation | removed | 0 |
| [A026](#a026) | Matching blockquotes in reply headers | adaptation | active | 1 |
| [A027](#a027) | Incoming Money transfer notices | adaptation | active | 1 |
| [A028](#a028) | Media download route fallback | adaptation | active | 1 |

<a id="a001"></a>

## A001 — Android build credentials and runtime skeleton

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change).

Adds fork-specific API credentials from local.properties and the Kotlin/tele runtime skeleton (TeleConfig, TeleHooks, tele.db) that later Android changes build on. This is Android-only build and storage foundation.

| patch |
|---|
| [`0001-misc-support-custom-api-credentials.patch`](../patches/android/0001-misc-support-custom-api-credentials.patch) |
| [`0002-misc-enable-kotlin-and-add-the-tele-skeleton.patch`](../patches/android/0002-misc-enable-kotlin-and-add-the-tele-skeleton.patch) |

<a id="a002"></a>

## A002 — Android packaging, branding and launcher icons

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *rename the app to tele*; *call the app tele everywhere*; *new tele app and tray icons*

Renames the app and fork packages, disables stock Google services, overrides user-visible app names, and ships the Android adaptive launcher, notification and settings icons. The packaging, string overrides and generated icon assets are Android-specific work; the naming and icon feature follows the desktop.

| patch |
|---|
| [`0004-misc-call-the-app-tele.patch`](../patches/android/0004-misc-call-the-app-tele.patch) |
| [`0006-misc-use-fork-package-names.patch`](../patches/android/0006-misc-use-fork-package-names.patch) |
| [`0007-misc-disable-google-services-integration.patch`](../patches/android/0007-misc-disable-google-services-integration.patch) |
| [`0033-feat-call-the-app-tele-in-its-own-texts.patch`](../patches/android/0033-feat-call-the-app-tele-in-its-own-texts.patch) |
| [`0034-feat-tele-launcher-and-settings-icons.patch`](../patches/android/0034-feat-tele-launcher-and-settings-icons.patch) |
| [`0040-feat-apply-the-generated-icon-set.patch`](../patches/android/0040-feat-apply-the-generated-icon-set.patch) |
| [`0085-fix-finish-tele-branding-and-settings.patch`](../patches/android/0085-fix-finish-tele-branding-and-settings.patch) |
| [`0267-fix-call-the-app-tele-in-unsupported-messages.patch`](../patches/android/0267-fix-call-the-app-tele-in-unsupported-messages.patch) |

<a id="a003"></a>

## A003 — Native tele settings, navigation and search

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *add a tele section to the settings*; *group and search tele settings*; *regroup tele settings pages*; *collapsible sub-toggles in tele settings*; *trim settings descriptions*

Builds the Android tele settings tree: section pages, grouped rows, collapsible sub-options, and stock settings-search integration that opens and highlights the matching row. Includes Android-side fixes for search results and rows; the settings architecture is native Android work around the desktop settings feature.

| patch |
|---|
| [`0003-feat-add-the-tele-settings-section.patch`](../patches/android/0003-feat-add-the-tele-settings-section.patch) |
| [`0019-fix-apply-interface-toggles-without-restart.patch`](../patches/android/0019-fix-apply-interface-toggles-without-restart.patch) |
| [`0035-feat-split-tele-settings-into-sections-and-add-them-.patch`](../patches/android/0035-feat-split-tele-settings-into-sections-and-add-them-.patch) |
| [`0038-feat-icon-rows-for-tele-settings-sections.patch`](../patches/android/0038-feat-icon-rows-for-tele-settings-sections.patch) |
| [`0086-fix-polish-the-tele-settings-labels.patch`](../patches/android/0086-fix-polish-the-tele-settings-labels.patch) |
| [`0099-feat-search-jumps-to-the-setting.patch`](../patches/android/0099-feat-search-jumps-to-the-setting.patch) |
| [`0106-feat-use-the-chat-list-search.patch`](../patches/android/0106-feat-use-the-chat-list-search.patch) |
| [`0117-feat-regroup-tele-settings.patch`](../patches/android/0117-feat-regroup-tele-settings.patch) |
| [`0118-feat-collapse-tele-setting-suboptions.patch`](../patches/android/0118-feat-collapse-tele-setting-suboptions.patch) |
| [`0141-fix-shorten-setting-descriptions.patch`](../patches/android/0141-fix-shorten-setting-descriptions.patch) |
| [`0253-fix-restore-lost-settings-search-results.patch`](../patches/android/0253-fix-restore-lost-settings-search-results.patch) |
| [`0254-fix-restore-three-missing-tele-settings-rows.patch`](../patches/android/0254-fix-restore-three-missing-tele-settings-rows.patch) |
| [`0256-fix-make-settings-search-case-insensitive.patch`](../patches/android/0256-fix-make-settings-search-case-insensitive.patch) |
| [`0280-feat-group-tele-menu-items-into-submenus.patch`](../patches/android/0280-feat-group-tele-menu-items-into-submenus.patch) |
| [`0284-fix-point-the-settings-search-at-real-rows.patch`](../patches/android/0284-fix-point-the-settings-search-at-real-rows.patch) |
| [`0305-fix-keep-other-changes-inside-their-settings-group.patch`](../patches/android/0305-fix-keep-other-changes-inside-their-settings-group.patch) |
| [`0311-feat-refresh-tele-settings.patch`](../patches/android/0311-feat-refresh-tele-settings.patch) — tele-only search and stock glass headers |
| [`0354-feat-add-search-history-to-tele-settings.patch`](../patches/android/0354-feat-add-search-history-to-tele-settings.patch) |
| [`0355-feat-animate-tele-settings-search-bar-expansion.patch`](../patches/android/0355-feat-animate-tele-settings-search-bar-expansion.patch) |

<a id="a004"></a>

## A004 — Local names and aliases with shared native editors

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *name people only for you*; *link usernames to profiles locally*

Adds Android editors for per-account local names and usernames: themed inline fields with delete, management screens in tele settings, and one shared alias dialog used by chat and profile menus. The feature follows desktop local names and aliases; the editor flow is native Android.

| patch |
|---|
| [`0030-feat-dim-the-name-and-alias-fields-and-allow-deletin.patch`](../patches/android/0030-feat-dim-the-name-and-alias-fields-and-allow-deletin.patch) |
| [`0031-feat-manage-local-names-and-aliases-from-tele-settin.patch`](../patches/android/0031-feat-manage-local-names-and-aliases-from-tele-settin.patch) |
| [`0032-feat-one-shared-alias-dialog-with-a-title-that-names.patch`](../patches/android/0032-feat-one-shared-alias-dialog-with-a-title-that-names.patch) |

<a id="a005"></a>

## A005 — Retained deleted messages, edit history and saved drafts

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *keep deleted messages*; *keep messages you delete yourself*; *keep the edit history of messages*; *show edit history as a chat*; *keep drafts on this device*; *save drafts for later*

Stores kept deleted messages, message edits and draft snapshots in tele.db and adds native screens for drafts and deleted messages. The desktop retention and draft features are reimplemented for Android storage and UI; the Android design is substantial, but the feature concept is not claimed as original.

| patch |
|---|
| [`0059-feat-keep-deleted-messages.patch`](../patches/android/0059-feat-keep-deleted-messages.patch) |
| [`0060-feat-keep-the-edit-history-of-messages.patch`](../patches/android/0060-feat-keep-the-edit-history-of-messages.patch) |
| [`0061-feat-save-drafts-for-later.patch`](../patches/android/0061-feat-save-drafts-for-later.patch) |
| [`0063-fix-saved-drafts-and-deleted-replies.patch`](../patches/android/0063-fix-saved-drafts-and-deleted-replies.patch) |
| [`0129-feat-redesign-saved-drafts.patch`](../patches/android/0129-feat-redesign-saved-drafts.patch) |
| [`0130-feat-redesign-deleted-messages.patch`](../patches/android/0130-feat-redesign-deleted-messages.patch) |
| [`0140-feat-keep-deleted-chats-and-topics.patch`](../patches/android/0140-feat-keep-deleted-chats-and-topics.patch) |
| [`0338-fix-keep-deleted-messages-on-repeated-deletes.patch`](../patches/android/0338-fix-keep-deleted-messages-on-repeated-deletes.patch) — repeated server delete updates no longer wipe kept messages |
| [`0431-fix-guard-null-delegate-on-link-long-press-in-chat-m.patch`](../patches/android/0431-fix-guard-null-delegate-on-link-long-press-in-chat-m.patch) — null delegate guard on link long press and cell delegate for edit history |

<a id="a006"></a>

## A006 — Public tele server, Argon2 and crash bridge

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *apply verification and marks from the tele server*; *show checkmarks and custom verification everywhere*; *clear server data and explain custom verifications*; *usernames from the tele server*; *send crash reports to the tele server*

Adds the Android client for the public tele server: hashed badge feed, Argon2 helper, server usernames, badge rendering hooks, refresh and clear, and the crash-report upload bridge. It only downloads public data and sends no account data, matching the desktop server feature.

| patch |
|---|
| [`0064-feat-add-a-tele-server-client-skeleton.patch`](../patches/android/0064-feat-add-a-tele-server-client-skeleton.patch) |
| [`0065-feat-add-an-argon2-helper.patch`](../patches/android/0065-feat-add-an-argon2-helper.patch) |
| [`0066-feat-add-a-tele-crash-reporter-skeleton.patch`](../patches/android/0066-feat-add-a-tele-crash-reporter-skeleton.patch) |
| [`0067-feat-show-server-verification-badge-in-profiles.patch`](../patches/android/0067-feat-show-server-verification-badge-in-profiles.patch) |
| [`0068-feat-show-tele-custom-badges-everywhere.patch`](../patches/android/0068-feat-show-tele-custom-badges-everywhere.patch) |
| [`0069-feat-show-tele-server-usernames.patch`](../patches/android/0069-feat-show-tele-server-usernames.patch) |
| [`0070-feat-keep-tele-server-data-fresh.patch`](../patches/android/0070-feat-keep-tele-server-data-fresh.patch) |
| [`0071-feat-explain-tele-badges-in-profiles.patch`](../patches/android/0071-feat-explain-tele-badges-in-profiles.patch) |
| [`0072-feat-show-tele-badges-in-bubbles-and-settings.patch`](../patches/android/0072-feat-show-tele-badges-in-bubbles-and-settings.patch) |
| [`0073-feat-find-chats-by-server-aliases.patch`](../patches/android/0073-feat-find-chats-by-server-aliases.patch) |
| [`0074-feat-offer-to-send-crash-reports-on-start.patch`](../patches/android/0074-feat-offer-to-send-crash-reports-on-start.patch) |
| [`0311-feat-refresh-tele-settings.patch`](../patches/android/0311-feat-refresh-tele-settings.patch) — single verification checkmark in forwards |

<a id="a007"></a>

## A007 — Android updater, release notes and local tele chat

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *update from the tele github releases*; *show what's new in tele after an update*; *show new settings after an update*; *browse every tele version's changes*; *what's new as a settings page with live toggles*

Implements the Android in-app updater (APK feed, SHA-256, resume and retry), a local "tele" changelog chat, per-version history and live new-settings toggles. The update flow is Android-specific; the release-notes and what's-new behavior follows the desktop.

| patch |
|---|
| [`0075-feat-update-from-the-tele-github-releases.patch`](../patches/android/0075-feat-update-from-the-tele-github-releases.patch) |
| [`0076-feat-show-what-s-new-in-a-local-tele-chat.patch`](../patches/android/0076-feat-show-what-s-new-in-a-local-tele-chat.patch) |
| [`0077-feat-show-new-settings-after-an-update.patch`](../patches/android/0077-feat-show-new-settings-after-an-update.patch) |
| [`0108-fix-resume-an-interrupted-update-download.patch`](../patches/android/0108-fix-resume-an-interrupted-update-download.patch) |
| [`0197-feat-every-version-s-changes.patch`](../patches/android/0197-feat-every-version-s-changes.patch) |
| [`0198-feat-what-s-new-with-live-toggles.patch`](../patches/android/0198-feat-what-s-new-with-live-toggles.patch) |
| [`0199-fix-retry-dropped-update-downloads.patch`](../patches/android/0199-fix-retry-dropped-update-downloads.patch) |
| [`0342-feat-mark-new-tele-toggles-with-NEW.patch`](../patches/android/0342-feat-mark-new-tele-toggles-with-NEW.patch) |

<a id="a008"></a>

## A008 — Message shots and render pipeline

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *save messages as a picture*; *scale shots up to 4x and show your messages as incoming*; *choose what shots show*; *show skipped messages in shots*

Renders selected messages into a bitmap on Android with 1x-4x scale, incoming-style own messages, configurable visibility and skipped-message markers; fixes sender and badge rendering and normalizes docked-shot sending. The rendering code is Android-native work around the desktop shot feature.

| patch |
|---|
| [`0082-feat-save-messages-as-a-picture.patch`](../patches/android/0082-feat-save-messages-as-a-picture.patch) |
| [`0251-feat-show-skipped-messages-in-shots.patch`](../patches/android/0251-feat-show-skipped-messages-in-shots.patch) |
| [`0259-fix-keep-the-sender-of-my-messages-in-shots.patch`](../patches/android/0259-fix-keep-the-sender-of-my-messages-in-shots.patch) |
| [`0260-fix-keep-badges-clear-of-names-and-restore-shot-tags.patch`](../patches/android/0260-fix-keep-badges-clear-of-names-and-restore-shot-tags.patch) |
| [`0261-fix-send-docked-shots-like-normal-shots.patch`](../patches/android/0261-fix-send-docked-shots-like-normal-shots.patch) |
| [`0311-feat-refresh-tele-settings.patch`](../patches/android/0311-feat-refresh-tele-settings.patch) — Russian and Ukrainian Shot options |

<a id="a009"></a>

## A009 — Notification center, presence and service notices

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *notify when people come online*; *notification centre*; *rate-limit notices for slowmode and download throttling*; *mentions and replies in the notification centre*; *reply and mention badges in the notification centre*; *notification centre shows whole entries*; *copied values in the notification centre*; *server notices*

Adds the on-device notification center and its Android integrations: tgnet flood-wait hook, presence notifications, mention and reply entries, badges, full entries, copied-value logging, tele toasts and server notices. The subsystem is ported, with the JNI hook and Android UI written here.

| patch |
|---|
| [`0200-feat-notify-when-people-come-online.patch`](../patches/android/0200-feat-notify-when-people-come-online.patch) |
| [`0206-feat-notifications-center.patch`](../patches/android/0206-feat-notifications-center.patch) |
| [`0207-feat-rate-limit-notice-filters.patch`](../patches/android/0207-feat-rate-limit-notice-filters.patch) |
| [`0208-feat-mentions-and-replies-in-center.patch`](../patches/android/0208-feat-mentions-and-replies-in-center.patch) |
| [`0209-feat-reply-and-mention-badges.patch`](../patches/android/0209-feat-reply-and-mention-badges.patch) |
| [`0210-feat-full-center-entries.patch`](../patches/android/0210-feat-full-center-entries.patch) |
| [`0211-feat-copied-values-in-center.patch`](../patches/android/0211-feat-copied-values-in-center.patch) |
| [`0212-feat-server-notices.patch`](../patches/android/0212-feat-server-notices.patch) |
| [`0213-feat-log-tele-toasts.patch`](../patches/android/0213-feat-log-tele-toasts.patch) |
| [`0317-fix-hide-login-notification-codes.patch`](../patches/android/0317-fix-hide-login-notification-codes.patch) — hide service login codes and copy actions in system notifications and popup previews |

<a id="a010"></a>

## A010 — Diagnostics, MTProto tools and memory reports

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *capture and inspect mtproto*; *add the mtproto console*; *send crash reports to the tele server*; *send crash reports without a dump*; *report freezes*

Adds Android diagnostics: memory data in crash reports, OOM heap snapshots, Java-side MTProto capture and inspection, a schema-driven MTProto console, no-dump and freeze reports, and foreground-only freeze gating. The Android tooling and crash surfaces are native work; capture and console behavior follows the desktop.

| patch |
|---|
| [`0234-feat-memory-in-crash-reports.patch`](../patches/android/0234-feat-memory-in-crash-reports.patch) |
| [`0235-feat-memory-snapshot-on-out-of-memory.patch`](../patches/android/0235-feat-memory-snapshot-on-out-of-memory.patch) |
| [`0236-feat-capture-and-inspect-mtproto.patch`](../patches/android/0236-feat-capture-and-inspect-mtproto.patch) |
| [`0237-feat-add-the-mtproto-console.patch`](../patches/android/0237-feat-add-the-mtproto-console.patch) |
| [`0238-feat-add-diagnostic-reports.patch`](../patches/android/0238-feat-add-diagnostic-reports.patch) |
| [`0306-fix-limit-freeze-reports-to-foreground-stalls.patch`](../patches/android/0306-fix-limit-freeze-reports-to-foreground-stalls.patch) |
| [`0432-fix-filter-background-low-memory-exits-and-log-exit-.patch`](../patches/android/0432-fix-filter-background-low-memory-exits-and-log-exit-.patch) — filter background LMK/signal exits and log dead process memory in diagnostics |

<a id="a011"></a>

## A011 — Wallet engine Android integration

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *take wallet-engine from gettele/money for private keys*; *import wallets from private keys*; *copy secret words without waiting*; *turn on the wallet before telegram does*

Builds the Android wallet engine with private-key support, key rotation and backup, import and recovery screens, pasted-word handling and phrase-sheet scrolling. The engine integration and NDK bridge are Android work built on the desktop wallet-engine feature.

| patch |
|---|
| [`0239-build-wallet-engine-with-private-keys.patch`](../patches/android/0239-build-wallet-engine-with-private-keys.patch) |
| [`0240-feat-wallet-keys.patch`](../patches/android/0240-feat-wallet-keys.patch) |
| [`0268-feat-recover-wallets-from-an-address-and-12-words.patch`](../patches/android/0268-feat-recover-wallets-from-an-address-and-12-words.patch) |
| [`0324-fix-bound-wallet-data-parsing.patch`](../patches/android/0324-fix-bound-wallet-data-parsing.patch) |

<a id="a012"></a>

## A012 — Android scripting host and native scripting UIs

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *scripting prototype*; *let scripts give their menu items icons*

Adds the QuickJS-ng JNI host, per-account script runtimes, grants and sandboxing, and native Android surfaces for menus, links, notifications, shared files, compose, player, calls, message actions, script text and logs. The host and UI are Android-native implementations of the desktop scripting prototype.

| patch |
|---|
| [`0246-feat-add-android-scripting-runtime.patch`](../patches/android/0246-feat-add-android-scripting-runtime.patch) |
| [`0247-feat-give-script-menus-icons.patch`](../patches/android/0247-feat-give-script-menus-icons.patch) |
| [`0279-fix-expose-message-actions-under-both-names.patch`](../patches/android/0279-fix-expose-message-actions-under-both-names.patch) |
| [`0288-feat-add-schedules-the-theme-and-settings-pages-to-s.patch`](../patches/android/0288-feat-add-schedules-the-theme-and-settings-pages-to-s.patch) |
| [`0289-feat-let-scripts-intercept-links.patch`](../patches/android/0289-feat-let-scripts-intercept-links.patch) |
| [`0290-feat-let-scripts-hide-notifications.patch`](../patches/android/0290-feat-let-scripts-hide-notifications.patch) |
| [`0291-feat-let-scripts-keep-shared-files-away.patch`](../patches/android/0291-feat-let-scripts-keep-shared-files-away.patch) |
| [`0292-feat-let-scripts-rewrite-the-message-field.patch`](../patches/android/0292-feat-let-scripts-rewrite-the-message-field.patch) |
| [`0293-feat-let-scripts-follow-the-player.patch`](../patches/android/0293-feat-let-scripts-follow-the-player.patch) |
| [`0294-feat-let-scripts-follow-calls.patch`](../patches/android/0294-feat-let-scripts-follow-calls.patch) |
| [`0295-feat-let-scripts-add-message-actions.patch`](../patches/android/0295-feat-let-scripts-add-message-actions.patch) |
| [`0296-feat-show-a-script-text-on-its-own-screen.patch`](../patches/android/0296-feat-show-a-script-text-on-its-own-screen.patch) |
| [`0297-fix-refresh-the-profile-a-script-wrote.patch`](../patches/android/0297-fix-refresh-the-profile-a-script-wrote.patch) |
| [`0298-fix-send-optional-script-request-fields.patch`](../patches/android/0298-fix-send-optional-script-request-fields.patch) |
| [`0299-fix-refresh-script-translations-and-show-text-dialog.patch`](../patches/android/0299-fix-refresh-script-translations-and-show-text-dialog.patch) |
| [`0300-fix-isolate-scripts-and-enforce-runtime-permissions.patch`](../patches/android/0300-fix-isolate-scripts-and-enforce-runtime-permissions.patch) |
| [`0301-fix-keep-script-decorations-out-of-message-edits.patch`](../patches/android/0301-fix-keep-script-decorations-out-of-message-edits.patch) |
| [`0302-fix-run-fetch-and-message-decorators-asynchronously.patch`](../patches/android/0302-fix-run-fetch-and-message-decorators-asynchronously.patch) |
| [`0303-feat-group-installed-scripts-together.patch`](../patches/android/0303-feat-group-installed-scripts-together.patch) |
| [`0304-fix-make-script-logs-selectable.patch`](../patches/android/0304-fix-make-script-logs-selectable.patch) |
| [`0428-feat-let-scripts-set-temporary-theme-accent-and-read.patch`](../patches/android/0428-feat-let-scripts-set-temporary-theme-accent-and-read.patch) |

<a id="a013"></a>

## A013 — Cross-cutting fork security boundaries

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change).

Hardens fork boundaries that stock Android does not cover: per-account script isolation and approvals, pending-reply ownership, streamer-mode secret windows, last-seen restoration, local-password recovery ownership, bounded regex, notice and update paths, and the published QuickJS and widget-engine memory-safety fixes in both vendored engines.

Widgets that stop before producing their loaded frame retain their failure state across unloading and show a failure label instead of an unfinished snapshot. Loaded snapshots remain available; sandbox memory limits are unchanged.

| patch |
|---|
| [`0307-security-harden-fork-boundaries.patch`](../patches/android/0307-security-harden-fork-boundaries.patch) |
| [`0316-fix-close-widget-engine-RCEs.patch`](../patches/android/0316-fix-close-widget-engine-RCEs.patch) — both vendored QuickJS engines, the widget-sandbox and twidget pins, and PNG bit-depth validation |
| [`0324-fix-bound-wallet-data-parsing.patch`](../patches/android/0324-fix-bound-wallet-data-parsing.patch) — bounded dictionary parsing and the 16-library limit in the wallet engine |

<a id="a014"></a>

## A014 — Docked media composer

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** *attach media above the field (docked media)*; *caption docked media and bring it to parity with the send box*

Implements the Android media composer above the message field: docked photos, video, documents, shots and captioned stickers, per-chat and per-topic drafts, reordering, spoiler previews, drag animation, removal and send integration. The composer is a substantial native Android implementation of the desktop docked-media feature.

| patch |
|---|
| [`0084-feat-attach-media-above-the-field.patch`](../patches/android/0084-feat-attach-media-above-the-field.patch) |
| [`0169-feat-dock-shots-above-the-field.patch`](../patches/android/0169-feat-dock-shots-above-the-field.patch) |
| [`0250-feat-dock-captioned-stickers.patch`](../patches/android/0250-feat-dock-captioned-stickers.patch) |
| [`0255-fix-keep-docked-drafts-in-their-topic.patch`](../patches/android/0255-fix-keep-docked-drafts-in-their-topic.patch) |
| [`0269-feat-reorder-docked-media-dock-documents-and-keep-hq.patch`](../patches/android/0269-feat-reorder-docked-media-dock-documents-and-keep-hq.patch) |
| [`0270-feat-delay-docked-media-menu-and-keep-drag-priority.patch`](../patches/android/0270-feat-delay-docked-media-menu-and-keep-drag-priority.patch) |
| [`0271-feat-animate-docked-media-drag-and-removal.patch`](../patches/android/0271-feat-animate-docked-media-drag-and-removal.patch) |
| [`0272-feat-start-docked-drag-after-150ms.patch`](../patches/android/0272-feat-start-docked-drag-after-150ms.patch) |
| [`0273-feat-open-docked-media-menu-500ms-after-drag-readine.patch`](../patches/android/0273-feat-open-docked-media-menu-500ms-after-drag-readine.patch) |
| [`0274-refactor-one-long-press-for-the-docked-media-menu-an.patch`](../patches/android/0274-refactor-one-long-press-for-the-docked-media-menu-an.patch) |
| [`0275-fix-keep-docked-drag-working-while-the-long-press-me.patch`](../patches/android/0275-fix-keep-docked-drag-working-while-the-long-press-me.patch) |
| [`0276-fix-show-docked-media-menu-on-release-so-drag-stays-.patch`](../patches/android/0276-fix-show-docked-media-menu-on-release-so-drag-stays-.patch) |
| [`0308-docked-complete-media-composer.patch`](../patches/android/0308-docked-complete-media-composer.patch) |

<a id="a015"></a>

## A015 — Round video recording controls

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change).

Adds optional manual recording start and camera zoom controls to the Android round-video recorder. Round glass controls sit below the centered camera preview; holding a control opens a scrolling zoom ruler with a fixed pointer, glass zoom label and lens checkpoints, preserving the selected zoom. Preset changes animate the zoom. Lens discovery accounts for sensor size as well as focal length, rather than treating digital zoom values as separate cameras.

Rear controls always include wide/minimum, main 1× and telephoto/2× presets; additional accessible lenses add buttons. Digital fallbacks do not claim extra physical lenses, and zoom-out is limited to the camera's actual minimum. The active interval's button shows the current zoom. The ruler targets 5×, or the longest native telephoto above 5× plus 3×, clamped to hardware limits.
The ruler's actual maximum is also labeled and provides checkpoint haptics, without adding another preset button.
With a reply panel, pause and resume controls retain the same vertical position throughout the transition to the recorded-video preview.

The ruler maps its full range to 60% of the rail width. An independent, default-off “Keep zoom after pinching” option retains the current camera zoom after fingers lift, starts subsequent pinches from that zoom, and shares it with the optional buttons. A reverse pinch can zoom back out without buttons; a new recording resets the zoom.

| patch |
|---|
| [`0309-feat-improve-round-video-controls.patch`](../patches/android/0309-feat-improve-round-video-controls.patch) |
| [`0312-feat-retain-round-pinch-zoom.patch`](../patches/android/0312-feat-retain-round-pinch-zoom.patch) — compact ruler and optional retained pinch zoom |
| [`0434-feat-add-default-round-video-shape-and-auto-dual-cam.patch`](../patches/android/0434-feat-add-default-round-video-shape-and-auto-dual-cam.patch) — default round video shape selector, auto dual camera start and dual-mode zoom guard |

<a id="a016"></a>
## A016 — Wide-screen folder sidebar

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** compact icon-only folders.

Adds an optional vertical folder bar for tablets and unfolded phones. The native Android view reuses the stock folder controller for selection, locking and swipes, mirrors unread counters, and leaves phone and forwarding layouts unchanged. The bar remains available during search and in forum topics; selecting a folder closes that context. In two-pane mode the left pane grows by the bar width and keeps that width on every main tab (contacts, calls, settings, profile), preserving the stock chat-list width while leaving at least 320dp for the right pane. Message layout uses the remaining chat width so wide bubbles stay inside the pane. The bar recolors on theme switches and its separator uses the standard divider color.

| patch |
|---|
| [`0318-feat-add-wide-folder-sidebar.patch`](../patches/android/0318-feat-add-wide-folder-sidebar.patch) |

<a id="a017"></a>

## A017 — Photo shape padding

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** pad extreme image shapes for photo sending.

Stock Android turns a photo whose aspect ratio is wider than 10:1 into a file. The option instead pads the upload bitmap with the smallest black margins that reach Telegram's accepted shape, after stock's own EXIF rotation, HD sizing and JPEG quality. The original file on disk is untouched and sending as a file stays an unpadded file; the composer preview shows the padded shape.

| patch |
|---|
| [`0321-feat-pad-extreme-image-shapes-for-sending.patch`](../patches/android/0321-feat-pad-extreme-image-shapes-for-sending.patch) |

<a id="a018"></a>

## A018 — Per-media software volumes

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** separate music, video, voice and round video volumes.

Android has a single system volume stream, so the desktop's four saved volumes become four software gain levels (music, video, voice messages, round videos) applied inside the players. A value never raises stock's own volume, so system volume keys, mute, ducking and cast keep working, and 100% is exactly stock. Levels live in TeleConfig, are exported with settings and apply to the live player immediately. An optional switch also puts a volume button in the three players that carries the level: the video viewer's title bar next to its quality and speed controls, the full music player next to its speed control, and the chat mini-player (beside the close button for music, beside the speed control for voice and round videos). Each button opens the same kind of slider popup the stock speed control uses and writes the level of the media type it is currently playing.

| patch |
|---|
| [`0322-feat-set-separate-volumes-for-each-media-type.patch`](../patches/android/0322-feat-set-separate-volumes-for-each-media-type.patch) |

<a id="a019"></a>

## A019 — Composer editing helpers

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** optional composer editing helpers.

Three independent field helpers behind off-by-default switches: wrapping a selection in quotes, brackets, bold markers or backticks (and unwrapping it), auto-closing bracket and quote pairs with step-over and one-step pair deletion, and keeping a line's indentation on a new line. Auto-closing also completes a code block: three backticks at the end of a line add the blank body and the closing fence, with the cursor placed inside, unless the cursor is already inside an open fence. A single backtick never pairs on its own, matching the desktop, where it only wraps a selection. A paren that continues a typed emoticon like `:-(` stays literal instead of auto-closing. Implemented once in EditTextBoldCursor, so chats, topics, replies, edits and captions share it; every operation is one undo step and inserts plain text only.

| patch |
|---|
| [`0323-feat-add-optional-composer-editing-helpers.patch`](../patches/android/0323-feat-add-optional-composer-editing-helpers.patch) |

<a id="a020"></a>

## A020 — Chat picture editor

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change, after the Telegram-iOS "Customize Screenshot" proposal).

One sheet turns chat messages into pictures. It opens from a system screenshot of a chat (Android 14+ screen capture callback, or the gallery observer on older versions when photo access is already granted) and, replacing the Shot screen, from the message menu and the selection bar; it survives the chat pausing. Messages are hidden by swiping left, text is cut under spoiler dust through the stock text selection, a chat theme and day/night are previewed through the sheet's own resources provider without touching the chat (day/night opens in a circle from the switch), names stay as in contacts, use people's own names, read "Someone" or are renamed for this picture only, the badges next to names can be dropped, the Shot options (parts, incoming, dates, skipped, background, scale) sit behind Options, and an optional tele footer is drawn. A shot stays one picture while it fits in memory and otherwise splits into screen-tall pictures like a screenshot does; the pictures go through the stock share sheet as an album with a comment, or are copied, saved, shared or sent to the open chat. View-once, paid and protected messages are left out.

| patch |
|---|
| [`0325-feat-customize-chat-screenshots-before-sharing.patch`](../patches/android/0325-feat-customize-chat-screenshots-before-sharing.patch) |

<a id="a021"></a>

## A021 — Pin Saved Messages past the limit

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change).

Always on: Saved Messages can be pinned in the main chat list even when the pinned-chats limit is full. The limit alert is skipped when Saved Messages is pinned on its own and the avatar preview keeps its Pin item; Telegram gets the pin when there is room, otherwise it becomes a local pin through the existing local-pins storage even when that feature's own switch is off. A local pin survives restarts, a later server pin replaces it, and unpinning removes whichever pin is active. Other chats and folder-tab pins keep stock limits.

| patch |
|---|
| [`0326-feat-pin-saved-messages-past-the-limit.patch`](../patches/android/0326-feat-pin-saved-messages-past-the-limit.patch) |

<a id="a022"></a>

## A022 — Material You themes and custom palettes

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change, after Material 3 and the platform's dynamic color).

Adds three Material 3 themes to the stock theme engine as bundled at-theme assets (Material Light, Material Dark, Material AMOLED) whose color tokens are resolved locally from a seed. The seed comes from the Android 12+ system wallpaper palette, a color picked in the stock color picker, or a photo quantized on the device with Material's `QuantizerCelebi` and `Score`; only the resulting seed is stored, nothing of the photo is kept and nothing is uploaded. The chat background is flat from the same palette, true black in AMOLED.

The switch saves the previous day and night themes, the auto-night rule and the wallpaper, then puts Material into the stock day and night slots so Telegram's own day/night and auto-night setting keeps driving; switching it off restores all of it. The pre-Material wallpaper is only kept for that restore: while Material is on, a wallpaper chosen there is kept and survives restarts, and per-chat wallpapers keep their priority. The palette is re-read and re-applied when the app resumes. While enabled, Material has its own preview tile in the stock chat-settings appearance picker; choosing it turns the switch on, and choosing any other theme there or in browse themes turns Material off. The Material themes stay hidden in the stock theme pickers while the switch is off.

| patch |
|---|
| [`0333-feat-add-material-you-themes.patch`](../patches/android/0333-feat-add-material-you-themes.patch) |

<a id="a023"></a>

## A023 — Customizable bottom navigation bar

**Type:** `original` · **Status:** `active`

**Desktop references:** none (Android-only change; the desktop has windows, not a bottom bar).

Turns the main tab bar into a configurable list of up to six slots. The stock pages (Chats, Contacts, Calls, Settings, Profile) can be reordered and hidden, Chats is always the first page, and Calls and Settings are separate pages rather than one slot. Saved Messages or any chat can be added as a shortcut: the tab shows that chat's avatar, tapping it opens the chat fullscreen, and the tab carries the chat's unread count, with muted chats staying silent. Any non-chat slot can use any of the stock animated tab icons, which keep their fill animation.

The Edit tabs screen opens from a row under the settings toggle and from the long-press menus of the bar. It drags to reorder, adds and removes slots, picks icons, chooses which tabs show labels (all, the selected tab only, or none) and resets to the defaults. Every change rebuilds the bar immediately and keeps the selected tab. With the switch off the bar is exactly stock.

| patch |
|---|
| [`0337-feat-add-customizable-bottom-tabs.patch`](../patches/android/0337-feat-add-customizable-bottom-tabs.patch) |
| [`0420-feat-add-compact-bottom-bar-mode.patch`](../patches/android/0420-feat-add-compact-bottom-bar-mode.patch) |

<a id="a024"></a>

## A024 — Chat list keeps old dialogs

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** none (fixes a stock Android chat-list bug).

Chats from an older period could vanish from All chats and every folder. Dialog pagination used the oldest message of a loaded page as the `getDialogs` offset, including old pinned top messages, so everything between that date and the real page bottom was never fetched. `dialogsLoadedTillDate` was poisoned the same way, and `sortDialogs` then hid already-loaded old chats. The offset now uses the oldest non-pinned top message per dialog, tracked separately for channels; the till-date filter skips pinned dialogs and tracks channels separately. The same guards apply to the dialogs reset and migration paths. Opening, creating or updating a folder also loads any missing always-show dialogs from local storage and falls back to `messages.getPeerDialogs` for peers absent from the local dialogs cache.

| patch |
|---|
| [`0339-fix-stop-skipping-dialogs-by-date.patch`](../patches/android/0339-fix-stop-skipping-dialogs-by-date.patch) |

<a id="a025"></a>

## A025 — Desktop tele 29 parity

**Type:** `adaptation` · **Status:** `removed`

The combined desktop tele 29 bundle was split into one patch per feature. Pure desktop ports keep their desktop origin; substantial adaptations use A026–A028.

<a id="a026"></a>

## A026 — Matching blockquotes in reply headers

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** show matching blockquotes as reply quotes.

A display-only Android adaptation: when a reply begins with a leading blockquote whose raw text and inline entities uniquely match anywhere inside the ordinary text or rich message it answers, the source quote appears in the reply header with existing quote chrome and inline formatting. Tapping the header highlights the matched source offset. Existing server/manual quotes always win; media, albums, translations and mismatched or duplicate quotes stay stock.

| patch |
|---|
| [`0348-feat-promote-matching-reply-quotes.patch`](../patches/android/0348-feat-promote-matching-reply-quotes.patch) |

<a id="a027"></a>

## A027 — Incoming Money transfer notices

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** incoming money transfer notifications and badge.

Tracks inbound wallet transactions per account with a bounded, persisted seen-id baseline and a ten-minute fallback poll. New incoming transfers optionally create entries in tele's notification center and add a `+N` count next to Money in the chat menu until the wallet is opened. Both switches default off, `NO_MONEY` disables the tracker, and Telegram unread counters are untouched.

| patch |
|---|
| [`0351-feat-notify-incoming-money-transfers.patch`](../patches/android/0351-feat-notify-incoming-money-transfers.patch) |

<a id="a028"></a>

## A028 — Media download route fallback

**Type:** `adaptation` · **Status:** `active`

**Desktop references:** stalled media downloads fall back to the regular connection.

After two pre-data connect timeouts on one download slot, the native socket latches onto the regular DC route and switches address, temporary auth key, salt, init state and session together. Request tokens, chunk offsets and callbacks stay unchanged; sibling slots, CDN, uploads, established transfers and cached media keys/salts are left alone.

| patch |
|---|
| [`0344-fix-fall-back-stalled-downloads.patch`](../patches/android/0344-fix-fall-back-stalled-downloads.patch) |

<a id="a029"></a>

## A029 — Custom app fonts per UI role

**Type:** `original` · **Status:** `active`

Adds independent custom font selection per UI role (headings and names, message text, monospace and code, interface) with built-in presets and local `.ttf`/`.otf`/`.ttc` font file import validated off the UI thread. Includes a live preview card under `tele → interface → appearance → Fonts` and leaves stock rendering untouched while disabled.

| patch |
|---|
| [`0358-feat-add-custom-app-fonts-per-ui-role.patch`](../patches/android/0358-feat-add-custom-app-fonts-per-ui-role.patch) |

<a id="a030"></a>

## A030 — On-device speech to text without Premium

**Type:** `original` · **Status:** `active`

Adds a `tele → chats → Chat features` toggle (default off) that unlocks Telegram's on-device `tinyasr`/`tinylid` speech recognition features (Speech to Text settings, local voice transcription, dictation and live call captions) without requiring Telegram Premium, keeping server-side transcription untouched.

| patch |
|---|
| [`0359-feat-unlock-on-device-speech-to-text-without-premium.patch`](../patches/android/0359-feat-unlock-on-device-speech-to-text-without-premium.patch) |

<a id="a031"></a>

## A031 — Open chat calendar on floating date long press

**Type:** `original` · **Status:** `active`

Adds a `tele → chats → Chat features` toggle (default off) so long-pressing the floating date pill while scrolling a chat opens the chat `CalendarActivity` at that date while preserving stock tap-to-jump-up behavior.

| patch |
|---|
| [`0360-feat-open-calendar-on-floating-date-long-press.patch`](../patches/android/0360-feat-open-calendar-on-floating-date-long-press.patch) |

<a id="a032"></a>

## A032 — Generate colors for standard Telegram themes

**Type:** `original` · **Status:** `active`

Adds a `tele → interface → appearance` toggle (default off) that adds a Generate theme colors entry in Chat Settings to build native accents and 4-color gradient chat backgrounds for standard Telegram themes from the Android 12+ system palette or an image, with live preview.

| patch |
|---|
| [`0361-feat-generate-colors-for-standard-themes-from-system.patch`](../patches/android/0361-feat-generate-colors-for-standard-themes-from-system.patch) |

<a id="a033"></a>

## A033 — Enable News feed toggle and bottom bar tab

**Type:** `original` · **Status:** `active`

Adds a `tele → interface → bottom bar` toggle (default off) that enables the News feed tab and channel News actions regardless of the `news_feed` app config, and exposes News as a selectable tab in the custom bottom bar editor.

| patch |
|---|
| [`0362-feat-enable-news-feed-toggle-and-bottom-bar-tab.patch`](../patches/android/0362-feat-enable-news-feed-toggle-and-bottom-bar-tab.patch) |

<a id="a034"></a>

## A034 — Separate Chats and News channel actions

**Type:** `original` · **Status:** `active`

Adds a `tele → interface → bottom bar` toggle (default off) that offers a direct choice between Add to News and Add to Chats when joining a channel, and separates Move to News from direct Leave channel in the channel membership menu.

| patch |
|---|
| [`0363-feat-separate-channel-chats-and-news-actions.patch`](../patches/android/0363-feat-separate-channel-chats-and-news-actions.patch) |

<a id="a035"></a>

## A035 — Shot for News feed cards

**Type:** `original` · **Status:** `active`

Adds a Shot action to `NewsActivity` post menus when Shot is enabled, opening a preview sheet that renders the `FeedItemCell` card (expanded or compact, with optional backdrop) to copy, save or share as a PNG.

| patch |
|---|
| [`0366-feat-add-shot-for-news-feed-cards.patch`](../patches/android/0366-feat-add-shot-for-news-feed-cards.patch) |
| [`0376-feat-truncate-long-News-Shot-posts-by-default-with-F.patch`](../patches/android/0376-feat-truncate-long-News-Shot-posts-by-default-with-F.patch) |

<a id="a036"></a>

## A036 — User folders in News Added feed

**Type:** `original` · **Status:** `active`

Adds a glass folder tabs bar below the `For you / Added` switcher on the News `Added` tab (filtering via `feed.getFeed` `filter_id` for server folders with client-side fallback for local folders) and adds `Add to folder` actions to News post menus and News-only channel menus.

| patch |
|---|
| [`0367-feat-add-user-folder-tabs-and-folder-actions-to-news.patch`](../patches/android/0367-feat-add-user-folder-tabs-and-folder-actions-to-news.patch) |

<a id="a037"></a>

## A037 — Profile gift bubbles toggle

**Type:** `original` · **Status:** `active`

Adds a `tele -> profiles and ids -> Appearance` toggle (default off): `Disable profile gift bubbles` on high-performance devices to restore flat pinned gifts and the previous profile header/tabs layout, or `Profile gift bubbles` on other Android 13+ devices to opt in to orbiting AGSL gift bubbles.

| patch |
|---|
| [`0399-feat-add-profile-gift-bubbles-toggle.patch`](../patches/android/0399-feat-add-profile-gift-bubbles-toggle.patch) |

<a id="a038"></a>

## A038 — Collapsible long rich messages

**Type:** `original` · **Status:** `active`

Adds a `tele -> messages -> Rich messages` toggle (default off) with collapsible sub-options (`Count by` `Lines` or `Blocks`, configurable line/block limit) that collapses long rich messages with an animated bottom gradient fade and a stock-styled `Show all` / `Show less` button inside `RichMessageLayout`.

| patch |
|---|
| [`0400-feat-add-collapsible-long-rich-messages-toggle.patch`](../patches/android/0400-feat-add-collapsible-long-rich-messages-toggle.patch) |

<a id="a039"></a>

## A039 — Fullscreen music player

**Type:** `original` · **Status:** `active`

Adds a `tele -> interface -> Playback` toggle (default off) that replaces the compact `AudioPlayerAlert` sheet with a fullscreen edge-to-edge player featuring full-bleed artwork dissolved seamlessly into a blurred ambient background, Liquid Glass transport and utility buttons, speed and repeat/shuffle controls, optional volume control, and an in-player queue overlay.

| patch |
|---|
| [`0415-feat-add-fullscreen-music-player-with-liquid-glass-c.patch`](../patches/android/0415-feat-add-fullscreen-music-player-with-liquid-glass-c.patch) |

<a id="a040"></a>

## A040 — Disable pinch zoom in media grids

**Type:** `original` · **Status:** `active`

Adds a `tele -> interface -> Lists` toggle (default off) that disables `GridZoomController` pinch-to-zoom column resizing in shared media, the attachment gallery and bot previews, and restores the standard 3-column gallery layout (4 on wide screens).

| patch |
|---|
| [`0418-feat-disable-pinch-zoom-in-media-grids.patch`](../patches/android/0418-feat-disable-pinch-zoom-in-media-grids.patch) |

<a id="a041"></a>

## A041 — Sticker size slider

**Type:** `original` · **Status:** `active`

Adds a `tele -> chats -> Sticker size` slider (`50%` to `100%`, default `100%`) with a live chat preview using a tele mascot sticker and dynamic preview messages.

| patch |
|---|
| [`0419-feat-add-sticker-size-setting.patch`](../patches/android/0419-feat-add-sticker-size-setting.patch) |

<a id="a042"></a>

## A042 — Only hide own phone number

**Type:** `original` · **Status:** `active`

Adds a sub-toggle under `tele -> privacy -> Hide phone numbers in profiles` to hide only the active user's own phone number in settings, profiles and verification reminders while leaving other users' phone numbers visible.

| patch |
|---|
| [`0421-feat-allow-hiding-only-own-phone-number.patch`](../patches/android/0421-feat-allow-hiding-only-own-phone-number.patch) |

<a id="a043"></a>

## A043 — Hide bottom bar in channels

**Type:** `original` · **Status:** `active`

Adds a `tele -> chats` toggle (default off) that hides the bottom Mute/Unmute and Gift bar in read-only channels you are already subscribed to while keeping Join and Discussion controls intact.

| patch |
|---|
| [`0422-feat-hide-bottom-bar-in-channels.patch`](../patches/android/0422-feat-hide-bottom-bar-in-channels.patch) |

<a id="a044"></a>

## A044 — 10-band audio equalizer

**Type:** `original` · **Status:** `active`

Adds a `tele -> interface -> Playback -> Audio equalizer` screen with a 10-band RBJ peaking software EQ (32 Hz to 16 kHz), interactive draggable frequency curve, presets and direct access from both the fullscreen and stock audio players.

| patch |
|---|
| [`0425-feat-add-10-band-audio-equalizer.patch`](../patches/android/0425-feat-add-10-band-audio-equalizer.patch) |

<a id="a045"></a>

## A045 — Live Activity status bar updates

**Type:** `original` · **Status:** `active`

Adds Android 16+ Promoted Ongoing Live Updates (`tele -> notifications -> Live Activity`, default off) showing active user downloads with mascot progress tracking, new message previews with AvatarShape-matched avatars and cross-device read sync, optional music playback progress, background status timer, and up to three customizable quick-toggle buttons.

| patch |
|---|
| [`0426-feat-add-Live-Activity-status-bar-updates.patch`](../patches/android/0426-feat-add-Live-Activity-status-bar-updates.patch) |

<a id="a046"></a>

## A046 — Accent from playing music

**Type:** `original` · **Status:** `active`

Adds a `tele -> interface -> Appearance` toggle (default off) that temporarily tints the active Material or built-in Telegram theme accent from the cover of the currently playing song using inline stripped thumbnails and lightweight document thumbnails without waiting for the full audio file to download, restoring the user's own accent when playback stops.

| patch |
|---|
| [`0429-feat-add-toggle-to-tint-theme-accent-from-playing-mu.patch`](../patches/android/0429-feat-add-toggle-to-tint-theme-accent-from-playing-mu.patch) |

<a id="a047"></a>

## A047 — Hide star prompt, copy photo, linked channel card and post forward count

**Type:** `original` · **Status:** `active`

Adds four toggles (default off): hide the suggested Star reaction button on channel posts when no stars have been sent, add a Copy photo action to the media viewer menu, show a native linked parent channel card in discussion group profiles, and display the forward count next to views on channel posts.

| patch |
|---|
| [`0430-feat-add-hide-star-prompt-copy-photo-linked-channel-.patch`](../patches/android/0430-feat-add-hide-star-prompt-copy-photo-linked-channel-.patch) |

