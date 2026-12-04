// The method's caps (guard.py, "Sub-agents and workflows"): every agent goes through capped(), which
// checks the agents spawned and the output tokens spent since this script started against CAPS before
// each one, and at the cap spawns nothing more, returns null and says what it dropped.
const START = budget.spent()
let SPAWNED = 0
const DROPPED = []
async function capped(prompt, opts) {
  if (SPAWNED >= CAPS.agents || budget.spent() - START >= CAPS.tokens) {
    DROPPED.push((opts && opts.label) || String(prompt).slice(0, 60))
    log('cap reached (' + SPAWNED + ' agents, ' + (budget.spent() - START) + ' tokens): dropped ' + DROPPED.length)
    return null
  }
  SPAWNED++
  return agent(prompt, opts)
}
