# Game Analytics & Admin Bot — Project Summary

> ⚠️ **Content Notice:** This project was built for a browser-based online game with mature themes. The bot handles in-game mechanics that reference **violence** (faction warfare, attacks, combat stats), **drug use** (in-game items such as Xanax, alcohol, cannabis, and other narcotics used as game mechanics), and **sexual content** (the game contains adult themes as part of its world). All references within this codebase are strictly in the context of game data processing and automation — no real-world harmful content is generated or promoted.

---

## Overview

A full-stack Discord bot ecosystem built in Python to serve as the analytics, automation, and administration backbone for a competitive online gaming organisation managing **three concurrent factions** with hundreds of active members. The project is split across two bots — a **Game Analytics & Admin Bot** (`PlunderBot.py`) and a **Company Management Bot** (`Company_Bot.py`) — both running in production.

This is a solo-built, production-deployed system handling real-time data for active communities.

---

## Technical Stack

- **Language:** Python 3.x
- **Framework:** `discord.py` (slash commands via `app_commands`)
- **Async I/O:** `aiohttp` for concurrent, non-blocking API calls
- **Data Processing:** `pandas`, `numpy`
- **Visualisation:** `matplotlib` (line charts, bar charts, stacked distribution graphs)
- **Spreadsheet Generation:** `openpyxl`, `xlsxwriter` (in-memory XLSX export)
- **Environment Management:** `python-dotenv`
- **External APIs:** Torn City REST API (v1 & v2), TornStats API
- **Deployment:** Production environment with live Discord bot tokens

---

## Architecture Highlights

### Intelligent API Key Rotation (`ApiKeyRotator` / `FactionApiKeyRotator`)
A custom-built, async API key management system featuring:
- **Concurrent key validation** at startup using `asyncio.gather`
- **Tiered error handling** — distinguishes between permanently invalid keys, rate-limited keys (with configurable cooldown windows), and transient network failures
- **Exponential backoff** with up to 3 retries per key
- **Automatic recovery** — expired cooldowns are detected and keys re-validated without restart
- **Per-faction key pools** supporting isolated rate limit budgets across three factions simultaneously

### Real-Time Data Pipeline
- Async batch processing of attack logs with a **configurable semaphore** (`asyncio.Semaphore`) to enforce API concurrency limits
- Incremental timestamp-based pagination to walk through large attack log windows without re-fetching seen records
- In-memory faction data caching (`FACTION_DATA_CACHE`) to avoid redundant API calls across commands

### Weighted Scoring & Analytics Engine
A multi-stat weighted scoring formula normalises member activity across heterogeneous metrics (Xanax consumption, energy refills, ranked war hits, energy drinks, stat enhancers, active hours) into a single comparable score — used to generate cross-faction leaderboards and XLSX reports updated on a 24-hour loop.

---

## Feature Set

### Game Analytics Bot (`PlunderBot.py`)

| Command | Search Code | Description |
|---|---|---|
| `/oc2_payouts` | `SC4` | Fetches completed organised crime results from the API and generates an XLSX payout sheet with per-member payment hyperlinks. Supports Pay-Per-Crime and Equal Distribution modes with configurable faction cut percentages. |
| `/cerank` | `SC5` | Fetches crime experience rankings for all faction members from the API and outputs a sorted XLSX leaderboard delivered to Discord. |
| `/warpayouts` | `SC6` | Pulls the full attack log for a ranked war window, calculates weighted contributions per member (war hits, assists, chain hits, interrupts, losses), and outputs a ranked XLSX payout sheet with clickable payment links. |
| `/playergraph` | `SC7` | Generates a time-series line chart (PNG) for a chosen player stat across a user-defined date window. Includes benchmark reference lines for Xanax consumption rates. |
| `/playerinfo` | `SC8` | Produces a paginated Discord embed summarising 10+ personal stats delta over 30/60/90/180/365-day windows, with integrated spy report and networth change tracking. Embeds are cached per timeframe for fast navigation. |
| `/factiontable` | `SC9` | Fetches and ranks all members of any faction by a chosen stat over a configurable period. Sends a rich embed to the requesting user's DMs alongside an XLSX export. |
| `/compare_member_data` | `SC10` | Cross-faction member comparison report across 7 stats for multiple faction IDs simultaneously. Outputs a formatted XLSX comparison sheet. |
| `/factionspies` | `SC11` | Retrieves battle stat spy data for every member of a target faction via TornStats API and sends per-member embeds with attack links, followed by a consolidated XLSX export. |
| `/exportspies` | `SC12` | Pulls TornStats spy data for a target faction and delivers a clean XLSX export as a Discord file attachment, without the per-member embed overhead of `/factionspies`. |
| `/startarmoryalerts` | `SC13` | Launches a scheduled background task (every 12 hours) that checks armory stock levels against configurable minimums and pings a designated Discord role when thresholds are breached. |
| `/stoparmoryalerts` | `SC14` | Stops the running armory alert background task. |
| `/consumablesummary` | `SC15` | Pulls live armory inventory across multiple item categories and returns a formatted embed summary. |
| `/compare_fac_stats` | `SC16` | Renders a side-by-side bar chart comparing two factions' battle stat distributions across Low/Mid/High stat ranges. |
| `/create_admin_panel` | `SC17` | Deploys a persistent ticket system with bug report, suggestion, and help ticket flows. Includes archive/delete controls and developer ping buttons. |
| `/enable_war_pings` | `SC20` | Starts a 10-second polling loop that monitors a faction member's message inbox for new faction newsletters, applies trigger-word detection with fuzzy matching (75% Levenshtein threshold via `difflib`), and pings a war role in the designated channel. Deduplicates by message ID and timestamp gating. |
| `/enable_dibs_bot` | `SC21` | Creates a live-updating (30-second refresh) hospital tracker panel for an enemy faction, showing members with ≤10 minutes remaining. Members claim attack priority via interactive buttons with 60-second auto-reset. Integrates spy stat lookup per member. |
| `/enable_recruitment_tracking` | — | Monitors the Torn City faction recruitment forum thread every 2 minutes. On new post detection, generates a full player profile embed with pagination buttons, recruit/decline workflow buttons (per faction), and auto-cleanup when all factions have made a decision. |
| `/enable_monthly_tables` | — | Gathers 30-day performance data for all faction members concurrently, generates a weighted leaderboard embed with stat navigation, and schedules a 24-hour auto-refresh loop. Includes a `Graphs` view with 5 chart types (daily averages, distributions, weighted score). |
| `/add_api_key` | `SC19` | Allows members to privately submit their Torn API key. The bot auto-detects the key access level (Public → Limited → Faction), appends it to the appropriate key pool in `.env`, and confirms with a contextual embed. |

---

### Company Management Bot (`Company_Bot.py`)

| Command | Search Code | Description |
|---|---|---|
| `/setupcontract` | — | Creates a tracked train contract for a customer, validating their Torn API key, fetching their initial train count, and generating a live-updating embed that recalculates trains received on a 1-minute loop. |
| `/restore_contracts` | — | Rehydrates all active contracts from a JSON persistence file after a bot restart, re-attaching live-update embeds to existing Discord messages. |
| `/director_panel_add` | — | Fetches full company data (profile, detailed financials, employees, stock) and renders a 3-page paginated embed (Financial / Employee / Upgrades) with a calculated profit/loss table, wage and ad budget breakdown, and employee effectiveness rankings. |
| `/upper_management` | — | Aggregates financial data across all registered companies into a combined overview panel with gross/net profit projections (daily/monthly/annual) and a downloadable XLSX report. |
| `/comp_recruit_mirror_enable` | — | Monitors the company recruitment forum thread and posts new applicants to a channel with a "Dibs on Recruit" interaction button for team members to claim outreach. |
| `/startcompanyreminders` | — | Schedules a weekly DM reminder to the requesting user on a chosen day and time using a dynamic job scheduler. |

---

## Engineering Decisions Worth Noting

- **No blocking I/O in the event loop** — all API calls use `aiohttp` with async context managers; `requests` is used only in isolated non-critical paths and is being incrementally replaced
- **In-memory file generation** — all XLSX and PNG outputs are constructed in `io.BytesIO` objects and never touch disk in production
- **Persistent state without a database** — contracts and configuration are persisted to `.env` and JSON files; a future iteration would replace this with a proper database layer
- **Separation of concerns across bots** — the two bots serve distinct operational contexts (faction analytics vs. company management) and are independently deployable
- **Graceful degradation** — commands check for missing data, invalid API responses, and Discord permission failures at every step, responding with informative ephemeral messages rather than silent crashes

---

## Scale

- Serves **3 active factions** and a company organisation simultaneously
- Handles **hundreds of members** across multiple Discord servers
- Processes **thousands of API calls** per command execution for war payout and faction table generation
- 24/7 production uptime with background task loops running continuously

---

*Built and maintained as a solo project. All configuration values (API keys, guild IDs, channel IDs) have been scrubbed from this repository.*
