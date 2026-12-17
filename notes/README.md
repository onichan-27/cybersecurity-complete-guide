# Study Notes

Session-by-session notes for [STUDY_PLAN.md](../STUDY_PLAN.md). The overall timeline is in [ROADMAP.md](../ROADMAP.md). For deeper theory and interview questions, use the [placement handbook](../handbook/README.md).

**Legal rule:** practise only on your own systems, practice labs, CTFs, or targets where you have written permission.

## How to use these notes

Each week has **five sessions of about 2 hours**. Sessions 1–4 teach the topics. Session 5 is usually for a script, your notes and a review.

1. Read the notes for the session.
2. Do the lab yourself. Type the commands instead of pasting them.
3. Answer **Check yourself** before opening the answers.
4. At the end of the week, use the **Pass this week when** line. If you cannot do it yet, repeat that session.

Words in capitals, such as `UBUNTU_ADDRESS`, are for you to replace.

## Contents

### Phase 0: Set up
- [Week 1: Lab setup](week-01.md)

### Phase 1: Test yourself, fill the gaps
- [Week 2: Self-test](week-02.md)
- [Week 3: Linux and Bash](week-03.md)
- [Week 4: Networking](week-04.md)
- [Week 5: Windows](week-05.md)
- [Week 6: Python and Git](week-06.md)

### Phase 2: Security fundamentals
- [Week 7: Principles, risk and identity](week-07.md)
- [Week 8: Cryptography and passwords](week-08.md)
- [Week 9: Threats, defences and hardening](week-09.md)

### Phase 3: Hands-on core
- [Week 10: Reconnaissance and OSINT](week-10.md)
- [Week 11: Nmap](week-11.md)
- [Week 12: Vulnerability assessment](week-12.md)
- [Week 13: Web applications and Burp Suite](week-13.md)
- [Week 14: Access control and authentication](week-14.md)
- [Week 15: SQL injection](week-15.md)
- [Week 16: XSS and CSRF](week-16.md)
- [Week 17: SSRF, file upload and command injection](week-17.md)
- [Week 18: APIs, OWASP Top 10 and your report](week-18.md)

### Week 19 onwards
There are no session notes for these weeks. Follow the topics in [STUDY_PLAN.md](../STUDY_PLAN.md).

## Example scripts

Try each task yourself first, then compare. They are in [scripts/](scripts/), with invented test data in [samples/](samples/).

| Week | Script |
|---|---|
| 3 | [failed_ips.sh](scripts/failed_ips.sh) |
| 6 | [failed_logins.py](scripts/failed_logins.py), [port_check.py](scripts/port_check.py), [show_headers.py](scripts/show_headers.py) |
| 8 | [salt_demo.py](scripts/salt_demo.py) |
| 11 | [nmap_table.py](scripts/nmap_table.py) |
| 15 | [sqli_demo.py](scripts/sqli_demo.py) |
| 16 | [escape_demo.py](scripts/escape_demo.py) |
| 17 | [command_demo.py](scripts/command_demo.py) |
| 19 | [email_info.py](scripts/email_info.py) |
| 23 | [brute_success.py](scripts/brute_success.py) |
| 36–38 | [ioc_match.py](scripts/ioc_match.py), [hash_manifest.py](scripts/hash_manifest.py), [timeline.py](scripts/timeline.py) |

## Tested and not tested

The finished scripts in `scripts/` were run on a Mac with the sample data. The Linux, Windows, Docker and Burp steps, and the short code examples inside the notes, have not been run on your VMs. If something behaves differently, check the tool's official documentation and write the difference in your notes.

## Progress

- [ ] Week 1
- [ ] Week 2
- [ ] Week 3
- [ ] Week 4
- [ ] Week 5
- [ ] Week 6 (portfolio: scripts)
- [ ] Week 7
- [ ] Week 8
- [ ] Week 9 (portfolio: hardening write-up)
- [ ] Week 10
- [ ] Week 11
- [ ] Week 12
- [ ] Week 13
- [ ] Week 14
- [ ] Week 15
- [ ] Week 16
- [ ] Week 17
- [ ] Week 18 (portfolio: assessment report)
