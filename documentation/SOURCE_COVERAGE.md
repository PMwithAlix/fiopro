# Source Coverage Report

**Repository:** PMwithAlix/fiopro  
**Snapshot commit:** 550f5a330d6a414a7c8a2da397f859c04fdecc3e  
**Snapshot date:** 2026-12-16  
**Coverage inventory:** 182 files / 185 tree entries

## Inventory result

The recursive Git tree was complete (`truncated=false`). It contains 182 files and 3 directory entries. No dedicated UX research export, screenshot directory, wireframe, Figma export, or Markdown research report was present in this snapshot. The visible repository is primarily a Vite/React compiled SPA mirror and Python extraction/simulation tooling.

The structured inventory is in `data/atlas.json` under `sources`. Each file has a repository path, type, group, GitHub source URL and review status.

## Content-inspected files

- `README_LOCAL.md`
- `site/index.html`
- `_tools/dump2.py`, `_tools/dump_api.py`, `_tools/explore.py`, `_tools/find_all.py`, `_tools/grab.py`
- `_tools/mirror.py`, `_tools/server.py`, `_tools/server_mock_otp.py`
- `_tools/test_flow.py`, `_tools/test_mock_otp.py`
- `site/assets/index-C4qwfpk_.js`
- `site/assets/PanelLayout-D5LpTLJT.js`, `PanelHomePage-Cdqufm5U.js`
- `LoginPage-DniAYY59.js`, `BookCourtPage--5So9a1J.js`, `BookingPage-BiH8BwH6.js`, `ApplyPage-DghZPfgz.js`, `InvitePage-DODHWGr5.js`
- `BookingDetailPage-ATQc8aM-.js`, `TournamentDetailPage-DUlzUZzU.js`, `SettingsPage-Cm1_Xsmp.js`
- `BookingsPage-C1o3wpnu.js`, `CalendarPage-5scvEE1b.js`, `FinancePage-Bu4pZQ26.js`
- `MembersPage-BEYmHFJK.js`, `CoachEditPage-kHJFckq0.js`, `AnnouncementsPage-Bi9K0lnI.js`
- `AthleteDetailPage-Dy_mFWqw.js`, `RecurringPage-BLC-HCi0.js`, `PackagesPage-Cy5WrrO-.js`
- `OrgSwitcherPage-4f16uEtQ.js`, `MyRegistrations-DuKCnguS.js`, `MyBookingsPage-W7GnTuQW.js`

All other files are indexed but are **not represented as fully content-reviewed**. Compiled/minified assets should be checked in systematic batches during deeper follow-up.

## Derived product coverage

- 72 route records discovered from compiled router declarations and named chunks.
- 6 journeys reconstructed from explicit UI code and/or simulator tests.
- 6 UX opportunities recorded as hypotheses or analytical interpretations.
- 0 screenshot files discovered in the repository tree.
- 0 quantitative user research datasets or conversion analytics discovered.

## Evidence boundaries

1. Route existence is direct code evidence; page purpose may be an interpretation of the route and module name.
2. Route declaration does not prove the page is enabled for every user or organization.
3. API-driven states, role permissions, actual data, availability and payment decisions are not fully knowable from static bundles.
4. Mock OTP behavior is local test/simulator behavior and is not a production authentication specification.
5. The six journeys are flows reconstructable from inspected source evidence, not proof that these are the only journeys in the product.
