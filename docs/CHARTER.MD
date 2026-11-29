# Project Charter: CampusEvent

**Course:** CMPE 331 – Software Engineering · **Group:** 14 · **Repository:** https://github.com/emir-heval-arda-harun/CMPE-331-project
**Last updated:** 29.11.2026, after the repository review ([#34](https://github.com/emir-heval-arda-harun/CMPE-331-project/issues/34)); see the [change history](#11-change-history).

## 1. Project Purpose and Objectives
The primary objective of this project is to develop a campus event platform designed for university students to easily organize, join, and track events of any kind (for example sports matches, study groups, board game nights, club meetings, or workshops). The system aims to eliminate the friction in finding people to take part in an activity, facilitate campus facility reservations without conflicts, and foster an active community through shared scheduling and event discovery.

Section 6 turns these objectives into measurable success criteria.


## 2. Stakeholders & Roles
* **Course instructor:** Tolga Ovatman
* **Reviewer:** Yeşim Yiğitbaşı (GitHub `yesimyigitbasi`): reviews the reports and the repository.
* **Product Owner:** Emre Arda Kum
* **Software Engineering Team (group 14):**

| Member | GitHub | Role | Main tasks in the [plan](plan/README.md) |
|---|---|---|---|
| Heval Hüseyin Demir | `HVLDMR` | Project Manager & Database Designer; team contact for the reviews | 1.1 Charter, 1.3 Requirement Analysis, 2.2 API & ER Diagrams, 3.1 Database, 3.2 Accounts & Profiles backend |
| Emre Arda Kum | `EmreArdaKum` | Product Owner & Backend Developer (events) | 1.1 Charter, 2.3 UI/UX Design, 3.4 Events backend |
| Emir Gül | `emirrgul` | Frontend Developer (web UI) & Security Tester | 1.2 Requirements Definition, 2.3 UI/UX Design, 3.5 Web UI, penetration tests |
| Harun Gündaş | `harungundas` | Backend Developer (facilities) | 1.2 Requirements Definition, 2.2 API & ER Diagrams, 3.3 Facilities backend, 3.6 Facilities web UI |
| Onur Alioğlu | `onurralioglu` | DevOps Engineer | 1.3 Requirement Analysis, 2.1 Cloud Infra Plan, 3.7 CI/CD, 4.4 Deployment |

The whole team shares the Software Design Report (2.4) and the testing and delivery tasks (4.1 to 4.5).
The course groups have six members. The sixth member assigned to group 14 never joined the project, and the instructor was informed; the work was planned and done by the five members above.
* **Potential users:**
    * University students looking to organize, join, and track campus events.
    * Campus facility management personnel overseeing hall, field, court and room reservations.
    * Admins (campus personnel such as student affairs) who approve or reject event requests before they are published.


## 3. Project Scope
### Project domain
Higher Education & Campus Life / Social Community Platform.
This project operates at the intersection of university campus life and event management. It focuses on enhancing student well-being and social connectivity by providing a centralized digital ecosystem for organizing and joining events of any category (sports, study, hobbies, clubs) within higher education institutions.

### In-Scope
* **User Authentication & Profile Management:**
  * Sign-up with a university e-mail address and a verification code, log in and log out.
  * Customizable user profiles displaying interests (free-text event categories) and availability.
* **Event Creation & Participation Management:**
  * Interfaces for students to create, browse, join, leave, and cancel events of any kind, with a free-text category and a participant capacity.
  * Filtering options based on category, date, time, and keyword.
* **Event Request Approval** (added on 17.11.2026 by [CR-01](change_requests/CR-01_admin_event_approval.md)):
  * A new event is an event request; an admin approves or rejects it before other students can see and join it.
* **Facility Coordination:**
  * Predefined campus facilities with capacities and schedules, so that users can plan events without location conflicts.
  * Facility staff can define facilities and block unavailable time periods.
* **Activity History:**
  * Students can see the events they have taken part in.

The use cases UC-01 to UC-12 describe this scope in detail ([use cases](requirements/README.md)).

### Out-of-Scope
* Financial Transactions & Payment Gateway Integration (No credit card or paid field booking features)
* Real-time GPS Tracking of Participants (Only predefined campus facility locations will be used)
* Direct University SIS/Banner Database Integration (Authentication relies on email domain verification rather than internal school APIs)
* Live Audio/Video Streaming, In-App Calling and In-App Chat (Students see event details and participant lists; there is no messaging feature)
* Native Mobile App Development for iOS/Android (The application will be developed as a responsive web platform; standalone app stores deployment is out-of-scope)


## 4. Technology Stack
### Backend Stack
* Python 3.12 with the Flask web framework
* PostgreSQL database (SQLAlchemy ORM, Alembic migrations)
* pytest for automated tests

### Frontend Stack
* HTML (Jinja2 templates)
* CSS (Bootstrap 5 for the responsive layout)
* JavaScript

### DevOps Stack
* GitHub (repository, pull requests, code review)
* GitHub Actions (continuous integration on every push and pull request: ruff, the tests on PostgreSQL 16 with coverage, bandit and pip-audit; a green `main` is deployed to Render)
* Render (cloud hosting with HTTPS and a managed PostgreSQL database)
* SonarQube Cloud (code quality analysis)

### AI Stack & Usage Strategy
* **Claude Code (Anthropic):**
  * *Application:* Used beyond autocomplete: drafting code and tests from the use cases, reviewing pull requests, and drafting reports and diagrams. [`CLAUDE.md`](../CLAUDE.md) holds the project rules the assistant has to follow.
* **ChatGPT (Research & Planning):**
  * *Application:* Utilized as a supplementary research assistant during the requirements phase to explore database schema best practices and conceptualize user workflows.
* **Rules for AI work:**
  * A team member reads, runs and reviews every AI-written change before it is merged.
  * AI work stays traceable: commits written with the assistant have a `Co-Authored-By: Claude` line, and pull request texts end with "Generated with Claude Code" (see the README, section *AI tools*).
  * Mistakes of the assistant that the team caught are listed in [`ai/mistakes_caught.md`](ai/mistakes_caught.md).
* AI tools are used only as development assistants; the CampusEvent application itself does not use an AI service.


## 5. Project Milestones
| Deliverable | Deadline | Pull request or release |
|---|---|---|
| Project Charter | 02.10.2026 23:59 | [#1](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/1) |
| Requirements Definition Report | 11.10.2026 23:59 | [#2](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/2) |
| Requirement Analysis Report | 18.10.2026 23:59 | [#5](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/5) |
| Software Design Report | 15.11.2026 23:59 | [#6](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/6) |
| Software Testing Report | PR 25.11.2026, PDF 29.11.2026 23:59 (moved by the instructor on 17.11.2026) | [#18](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/18), [#29](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/29), [#37](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/37), [#39](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/39), [#63](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/63) |
| Codebase | 30.11.2026 23:59 | release [v1.0.0](https://github.com/emir-heval-arda-harun/CMPE-331-project/releases/tag/v1.0.0) |
| Presentation | 30.11.2026 | slides on Learn |

The detailed schedule (WBS, Gantt and PERT charts, critical path of 71 days) is in the [project plan](plan/README.md).


## 6. Success Criteria
Added on 29.11.2026 after the repository review (#34). The criteria follow from the objectives in section 1; the last column is the result at the final delivery.

| Criterion | Measure | Result at delivery |
|---|---|---|
| All use cases work | UC-01 to UC-12 are implemented and usable on the live site | 12 of 12, live at https://campusevent-86ax.onrender.com |
| Every requirement is tested | Each use case, business rule and non-functional requirement has at least one automated test | UC 12/12, BR 18/18, NFR 7/7 ([testing report](testing/README.md)) |
| Tests pass on the real database | All tests pass in CI on PostgreSQL 16 | 479 passed, 0 failed, coverage 97 % ([CI run 46192370357](https://github.com/emir-heval-arda-harun/CMPE-331-project/actions/runs/46192370357)) |
| No facility booking conflicts | Two events cannot book the same facility time, also with requests at the same moment | Row lock in one transaction; integration test [`tests/db/test_booking_race.py`](../tests/db/test_booking_race.py) (risk R-01) |
| Only reviewed changes reach `main` | Since 18.11.2026, every change goes through a pull request with a teammate's approval | `main` is protected since 18.11.2026: one approving review, also for admins since 29.11.2026. Before that, #7 was merged without a review and reviewed afterwards ([AI mistakes caught, case 8](ai/mistakes_caught.md#8-merged-without-a-review)) |
| No open serious security findings | All findings of the penetration tests are fixed; no High or Critical findings | Web: 8 of 8 findings fixed ([pentest-web.md](tests/security/pentest-web.md)); deployment: no High or Critical findings ([deployment.md](tests/security/deployment.md)) |


## 7. Assumptions and Constraints
* Users are identified only by their university e-mail domain; there is no connection to university systems (SIS).
* The course deadlines in section 5 are fixed; only the instructor can move them.
* There is no budget: the project uses free tools and Render's free plan. On that plan the site sleeps after 15 minutes without requests, outgoing e-mail (SMTP) is blocked, so the live site sends no verification e-mails and only the verified demo users can log in, and the database expires on 22.12.2026 ([deployment notes](devops/README.md)).
* The team has five members instead of six (section 2).
* The backend uses Python only (decision F-06 of the Requirement Analysis Report).


## 8. Risks
The risk register is in the [Requirement Analysis Report, section 7](requirement_analysis_report.md#7-risk-analysis) (R-01 to R-07). How the main risks were handled:

| Risk | How it was handled |
|---|---|
| R-01 Double booking or overfull events | Transactions with a row lock on the facility, database constraints, and an integration test with requests at the same moment (task 4.2) |
| R-02 Verification e-mails are delayed | A resend option for the code (UC-01); on the live site e-mail is not available (section 7) |
| R-03 No slack on the critical path | High priority use cases were built first; the codebase was ready on 29.11.2026 (release v1.0.0) |
| R-05 Personal data of students | Hashed passwords (argon2id), HTTPS, and e-mail addresses are never shown to other users (NFR-05) |
| R-06 Documents inconsistent after the scope change | The charter's technology and AI sections were updated on 17.11.2026 (#6), the roles and scope on 29.11.2026 |


## 9. Communication and Decisions
* All work is tracked on GitHub: every task has its own branch and pull request, named after its WBS id (README, section *How we work*).
* `main` is protected: a pull request needs one approving review from a teammate before it is merged with a merge commit; this also applies to the repository admins.
* Teammates review each other's pull requests; Yeşim reviews the reports and the repository; the project manager is the team contact for the review issue (#34).
* A scope change is written as a change request in [`change_requests`](change_requests) (for example CR-01) and agreed in its pull request.


## 10. Approval
The team agreed on the first version of this charter in September 2026 and merged it in #1. Every later change was approved by a teammate in a pull request (section 11).


## 11. Change History
| Date | Change | Pull request |
|---|---|---|
| 26.09 to 30.09.2026 | First version | [#1](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/1) |
| 17.11.2026 | Technology stack: Python only, DevOps stack; AI stack without AI features in the app; chat moved out of scope | [#6](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/6) |
| 20.11.2026 | New date of the Software Testing Report | [#26](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/26) |
| 29.11.2026 | After the repository review: roles, team size, event request approval (CR-01) in scope, AI stack, milestones, new sections 6 to 11 | [#71](https://github.com/emir-heval-arda-harun/CMPE-331-project/pull/71) |
