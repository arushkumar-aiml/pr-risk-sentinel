# Sample Output

This is an example of the comment PR Risk Sentinel posts on a merge request.

---

### 🛡️ PR Risk Sentinel — Blast Radius Report

**Overall risk: 🟠 Medium** (score: 22)

This MR touches **3** file(s).

| File | Dependents | Test coverage | Risk |
|---|---|---|---|
| `src/auth/session.py` | 6 module(s) | ❌ none found | 🔴 High |
| `src/utils/cache.py` | 2 module(s) | ✅ | 🟢 Low |
| `src/api/routes/login.py` | 1 module(s) | ✅ | 🟢 Low |

**⚠️ No related tests found for:**
- `src/auth/session.py`

_Generated automatically from GitLab Orbit's dependency graph._

---

This is the kind of thing a reviewer used to have to figure out by manually
grepping the codebase. Now it's already waiting for them when they open the MR.
