#!/usr/bin/env python3
"""
build_briefs.py <slug>

Turns ads_raw.json into the two analysis files the dashboard reads:
  data/concept_synthesis.json  {concept_name: {proposition, demi_play}}
  data/briefs.json             {fbid_key: {concept, blurb, brief, demi_action}}

OpenAI ads are bucketed into concepts by copy keywords; Cursor ads already carry a
concept tag from capture. The strategic content (proposition / demi_play / brief /
demi_action) is authored per concept below. Demi = AI coworker in Slack/Teams.
"""
import os, re, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def slug_dir(slug):
    cfg = json.load(open(os.path.join(ROOT, "competitors.json")))
    return next(c["dir"] for c in cfg["competitors"] if c["slug"] == slug)

def fbid(fname):
    m = re.match(r"image_(\d+_\d+_\d+_n)\.", fname or "")
    return m.group(1) if m else None

# ---- concept catalogs (display name + strategy) ----
OPENAI = {
  "codex-build": {
    "name": "Codex · 'You can just build things'",
    "proposition": "Aspirational UGC-style hooks ('Got a creative vision?', 'turn your side quest into your main quest', 'ready to finally start that startup?') that sell Codex as the thing that turns an idea into a shipped product. Emotional, founder-flavored, not feature-led.",
    "demi_play": "Demi's equivalent of 'you can just build things' is 'you can just get it done.' Run a hook series where a stuck task ('that deck you've been avoiding', 'the follow-ups piling up in Slack') becomes done the moment Demi picks it up. Same aspirational, identity-led framing, pointed at knowledge work instead of code.",
    "brief": "9:16 UGC-energy video. Open on a relatable creative/founder ambition, cut to the thing existing because Codex built it. Warm, human, fast. Headline reused as the only on-screen text.",
    "demi_action": "Script 3 Demi hooks on the 'just get it done' identity (founder, ops lead, solo marketer). Generate as lower-third-captioned UGC video; CTA 'Try Demi free'.",
  },
  "codex-devloop": {
    "name": "Codex · developer-workflow proof",
    "proposition": "Concrete dev-pain demos: 'Fixing merge conflicts', 'Fixing broken PRs', 'Prototyping with Codex', 'turn complex changes into finished work'. Product-screen statics + short demos that prove competence on a named, painful job.",
    "demi_play": "Mirror the named-pain-then-proof structure for Demi's jobs: 'Clearing your inbox backlog', 'Turning a thread into a doc', 'Chasing the 6 people who owe you replies'. Show the actual Demi surface doing it, not a talking head.",
    "brief": "Static or 6-10s screen-capture. Title states the exact pain ('Fixing X with Demi'); visual shows before/after inside Slack/Teams. One-line subhead.",
    "demi_action": "Pick Demi's 3 highest-intent jobs, build a 'Fixing ___ with Demi' template (static + screen demo) per job. Reuse the same lockup so the set reads as a campaign.",
  },
  "codex-pro": {
    "name": "Codex Pro upsell ($100/mo)",
    "proposition": "Price-anchored upgrade ads: 'Codex on ChatGPT Pro, available now from $100/month', 'Ship faster'. Targets power users with a clear tier and speed promise.",
    "demi_play": "Demi can run an explicit plan-tier ad once pricing is public: anchor on hours saved per week vs seat price. Keep it for a retargeting audience, not cold.",
    "brief": "Clean static, price + speed claim, product chrome. No fluff.",
    "demi_action": "Hold until Demi has a paid tier to anchor; then build one retargeting static on 'hours back per week > seat price'.",
  },
  "codex-assistant": {
    "name": "Codex as a coworker (busywork)",
    "proposition": "The most Demi-adjacent OpenAI angle: 'Codex handles messages, appointments, and more to keep your business moving', 'handles busywork so you have less to worry about'. Positions Codex as an autonomous assistant, not just a coding tool.",
    "demi_play": "This is Demi's core territory and OpenAI is now renting it. Respond directly: Demi was built as the coworker that handles messages, scheduling and follow-through inside the tools you already use, no IDE required. Contrast 'a coding tool that also does chores' vs 'a coworker, natively'.",
    "brief": "Static or short demo of Demi clearing a real busywork queue (messages, scheduling) inside Slack. Headline owns the 'coworker' word.",
    "demi_action": "Run a comparison-style static: 'A coding tool moonlighting as an assistant vs a coworker built for it.' Make 'AI coworker' the headline Demi owns before OpenAI does.",
  },
  "chatgpt-business": {
    "name": "ChatGPT Business · 'your new collaborator'",
    "proposition": "Team/work positioning: 'Meet your new collaborator', 'smoother workflows so you can grow without the growing pains', 'AI built for sales / marketing', 'close your next deal faster'. Role- and outcome-targeted B2B.",
    "demi_play": "Demi already IS the collaborator; don't cede 'collaborator/coworker' to ChatGPT. Run role-targeted cuts (sales, marketing, ops) like OpenAI's 'AI built for ___', but show Demi acting across the workflow in Slack rather than a chat box you visit.",
    "brief": "Role-targeted static set. '[Role], meet your AI coworker.' Show one concrete win for that role. Swap copy + scene per role, keep layout fixed.",
    "demi_action": "Build an 'AI built for ___' parallel set (Demi for sales / marketing / ops). One layout, role-swapped copy + proof. Emphasize 'works where you work' vs a separate app.",
  },
  "creator-ugc": {
    "name": "Creator-whitelisted ChatGPT Business",
    "proposition": "High-volume creator/influencer whitelisting: ~14 near-identical ads running the same 'ChatGPT Business is a secure AI workspace for ambitious teams' copy from named handles (Erin Confortini, The Lucy Space, Sundas, Data Science Gal, Vincent Chan...). Borrowed credibility at scale via partner handles.",
    "demi_play": "This is the single most copyable tactic for Demi. Recruit 10-15 operator/creator voices (Slack-heavy teams, founders, ops influencers), whitelist one tight script, and let it run from their handles. Trust transfers far better than brand-account ads in this category.",
    "brief": "Creator-shot UGC from the partner's own handle. One locked script + CTA; let each creator's face/voice carry it. Native, not polished.",
    "demi_action": "Stand up a Demi creator-whitelisting program: a one-paragraph locked script, 10-15 handles, run via Partnership Ads. Use the demi-brand voice for the script. Start with 3 creators as a test cell.",
  },
  "brand-story": {
    "name": "Brand storytelling / real proof",
    "proposition": "Long-form narrative proof: James the structural engineer, a black-hole astrophysicist, an athlete cycling Antarctica, the Kallaway math-breakthrough explainer, and a Boston Children's rare-disease study. Documentary-style credibility and reach plays, not direct response.",
    "demi_play": "Demi can't match OpenAI's scale here, but the format is the lesson: one real customer's real outcome, told as a story, outperforms feature ads for trust. Film 1-2 mini case-study videos of a real team that runs on Demi.",
    "brief": "60-90s documentary cut of one real Demi customer: their work, the bottleneck, what changed. Real footage, minimal branding until the end card.",
    "demi_action": "Identify one flagship Demi customer; produce a single mini case-study video. Quality over volume; use it as the top-of-funnel trust asset.",
  },
}

CURSOR = {
  "creator-ugc": {
    "name": "Creator UGC · indie-builder whitelisting",
    "proposition": "Cursor's dominant strategy by volume (~39% of active ads): dozens of whitelisted indie-creator videos shot from the maker's own handle (Uthinh Pham's hot-cheetos font, Mixikid, Lingbuilds' weather station, ux.edward's coffee app, The Hippie Hacker 'I built an app while shopping'). Playful, hashtag-native (#CursorCreator, @trycursor), it sells Cursor through fun personal projects rather than enterprise proof.",
    "demi_play": "The single highest-leverage tactic on this board for Demi. Cursor proves creator-whitelisted UGC scales in this category. Demi's version targets operators/builders showing a real win Demi handled ('Demi cleared my whole inbox while I was in meetings'). Recruit a roster, whitelist from their handles, let authenticity carry it. Pair with OpenAI's same move: both top advertisers lean on it.",
    "brief": "Vertical, creator-shot, sound-off captioned. The maker narrates a real personal/work project and Demi's role in it from their own account. Native energy over polish; #-tagged.",
    "demi_action": "Launch a Demi creator program: 10-15 operator/builder handles, a light brief (not a locked script), run as Partnership Ads. Use demi-brand voice for the prompt. This is the most copyable tactic from both OpenAI and Cursor; prioritize it.",
  },
  "composer-2-5": {
    "name": "Composer 2.5 model launch",
    "proposition": "Heavy launch push for Cursor's own model: 'Composer 2.5 brings frontier-level coding intelligence at a fraction of the cost', 'specialized for coding tasks', 'intelligent, fast, and cost-efficient'. Product/model statics run at high volume.",
    "demi_play": "Demi doesn't sell a model, but the move is 'our own thing, frontier quality, lower cost.' If Demi has proprietary agent tech, name it and run a launch burst the same way. Otherwise borrow the 'frontier capability without the frontier price/effort' value frame.",
    "brief": "Product static, dark UI, model name as hero, one stat (quality or cost). Repeatable template for a launch burst.",
    "demi_action": "If Demi has a named capability worth a launch, build a Composer-style burst (one template, high frequency, 1-2 weeks). Otherwise skip; don't fake a model story.",
  },
  "multi-model": {
    "name": "Multi-model · 'no lock-in'",
    "proposition": "'Plan with one model, implement with another', 'every frontier model in one place', 'test three models, ship the best', 'no lock-in'. Sells optionality and neutrality as the wedge.",
    "demi_play": "Demi can own 'no lock-in' at the workflow layer: works across Slack, Teams, email, your stack, not a walled garden. Translate Cursor's model-neutrality into tool-neutrality for Demi.",
    "brief": "Static showing Demi spanning multiple tools/surfaces. Headline on freedom/no-lock-in.",
    "demi_action": "Run a 'no lock-in' static: Demi works across the tools you already pay for. Position against single-app assistants.",
  },
  "parallel-agents": {
    "name": "Parallel agents / 'team of agents'",
    "proposition": "'Build faster with a team of agents', 'Cursor agents run in parallel', 'delegate your backlog', 'run multiple agents to move through your backlog'. Sells throughput via parallelism.",
    "demi_play": "Demi's version of 'a team of agents' is 'a coworker who clears the whole backlog while you focus.' Same throughput promise, framed as delegation + peace of mind rather than parallel compute.",
    "brief": "Short demo/animation of a backlog draining as Demi works items in parallel. Headline on delegation.",
    "demi_action": "Build a 'delegate your backlog' demo: a Slack to-do list emptying as Demi handles each. CTA 'Hand it to Demi'.",
  },
  "tag-in-slack": {
    "name": "'Tag Cursor in Slack'",
    "proposition": "Direct Demi-territory: UGC videos of people tagging Cursor in Slack to investigate an issue and open a PR for review in-thread. Sells the in-Slack, tag-to-delegate motion.",
    "demi_play": "This is exactly Demi's native motion and Cursor is advertising into it. Demi should out-own '@mention me in Slack and it's handled' with louder, broader proof (not just code: docs, scheduling, follow-ups). Defend the category you were built for.",
    "brief": "Screen-capture UGC: @Demi in a real Slack thread, work happens, result posts back in-thread. Sound-off captions.",
    "demi_action": "Run a 'Tag Demi in Slack' UGC set across 3 job types (issue, doc, follow-up). Make it unmistakable that Demi lives in Slack natively.",
  },
  "review-demos": {
    "name": "'Review demos, not diffs'",
    "proposition": "'Review your agent's work, faster', 'Review demos, not diffs.' Sells a faster review/verification loop on agent output.",
    "demi_play": "Demi's parallel is 'review the outcome, not the busywork.' Show Demi delivering a finished, skimmable result (a summary, a draft, a posted update) you approve in seconds.",
    "brief": "Static/short clip contrasting a wall of work vs a clean Demi result you approve with one tap.",
    "demi_action": "Build an 'approve in seconds' creative: Demi hands back a done thing, you thumbs-up. Speed-of-review as the hook.",
  },
  "cursor-in-linear": {
    "name": "Cursor in Linear",
    "proposition": "'Assign Cursor to your Linear issues. Tag Cursor to investigate, fix, and create a PR.' Integration-led: meet developers inside the PM tool they already use.",
    "demi_play": "Integration-led ads work. Run Demi's equivalents for the tools Demi plugs into (Slack, Teams, Notion, Gmail): 'Assign it to Demi right from [tool].' Each integration is its own targeted creative.",
    "brief": "Static of the integration surface: assign-to-Demi inside the partner tool. One per integration.",
    "demi_action": "Build an integration creative per top Demi connector ('Assign it to Demi from Notion/Gmail/Slack'). Target each tool's user base.",
  },
  "cursor-mobile": {
    "name": "Cursor iOS / build from anywhere",
    "proposition": "New surface launch: 'Build from anywhere with Cursor iOS', 'build, iterate, and ship on the go'. Expands the product to mobile and advertises the freedom angle.",
    "demi_play": "If Demi has mobile or async reach, sell 'your coworker keeps working while you're away from your desk.' The emotional promise is freedom/continuity, same as Cursor's.",
    "brief": "Lifestyle clip: away from desk, Demi still handling things, result waiting when you're back.",
    "demi_action": "If mobile/async exists, run a 'Demi works while you're out' creative. Otherwise note as a gap vs Cursor.",
  },
  "origin-forge": {
    "name": "Origin · git forge waitlist",
    "proposition": "Teaser/waitlist campaign for a new product, 'Origin', Cursor's AI-native git forge: 'the AI-native git forge your team has been waiting for', 'finally, a forge that keeps up with your agents.' Statics driving waitlist signups for an unreleased product.",
    "demi_play": "The tactic to steal is the waitlist teaser: build demand for a not-yet-shipped Demi capability with a clean 'be first' creative. Cheap signal on what resonates before you build.",
    "brief": "Minimal teaser static: product name, one-line promise, 'Join the waitlist / be first.' Mystery + credibility.",
    "demi_action": "For Demi's next big capability, run a waitlist teaser now to gauge demand and build a launch list. One static, 'be first' CTA.",
  },
  "build-with-cursor": {
    "name": "Build with Cursor (product)",
    "proposition": "Core product brand: 'Build with Cursor', 'the new way to build software', 'go from prompt to PR', 'update your UI right in Cursor'. Straightforward product/feature ads.",
    "demi_play": "Demi's flagship brand line is the 'AI coworker' equivalent: 'Get it done with Demi.' Keep one always-on product creative that states the core promise plainly for cold traffic.",
    "brief": "Clean product static, core promise headline, Demi surface. The evergreen baseline ad.",
    "demi_action": "Maintain one evergreen 'Get it done with Demi' product creative as the always-on baseline for cold prospecting.",
  },
  "other": {
    "name": "Other / mixed",
    "proposition": "Assorted Cursor product and feature ads that don't cluster into a single dominant message.",
    "demi_play": "No specific play; watch for emerging patterns on the next scan.",
    "brief": "n/a",
    "demi_action": "Monitor on next scan for a new concept forming.",
  },
}

def classify_openai(ad):
    b = (ad.get("body","") + " " + ad.get("headline","")).lower()
    if re.search(r"\$100|chatgpt pro|ship faster with codex", b): return "codex-pro"
    if re.search(r"handles (messages|busywork)|appointments", b): return "codex-assistant"
    if "secure ai workspace for ambitious teams" in b: return "creator-ugc"
    if re.search(r"james costello|astrophysicist|black hole|antarctica|kallaway|unit distance|boston|o3 deep research|upgrade any space|pediatric", b): return "brand-story"
    if re.search(r"merge|broken prs|prototyp|complex changes|release-ready|idea to (implementation|prototype)|available with chatgpt|multiply your output|building partner|start building", b): return "codex-devloop"
    if re.search(r"you can just build things|creative vision|side quest|putting off that project|start that startup|working on something big|more roi|makes it real|idea to life", b): return "codex-build"
    if re.search(r"new collaborator|smoother workflows|momentum of your work|ai built for|close your next deal|unlock expert analysis", b): return "chatgpt-business"
    return "codex-build"

def main(slug):
    cdir = slug_dir(slug)
    ddir = os.path.join(ROOT, cdir, "data")
    ads = json.load(open(os.path.join(ddir, "ads_raw.json")))
    catalog = OPENAI if slug == "openai" else CURSOR

    briefs, used = {}, set()
    for ad in ads:
        ckey = classify_openai(ad) if slug == "openai" else (ad.get("concept") or "other")
        if ckey not in catalog: ckey = "other" if "other" in catalog else next(iter(catalog))
        used.add(ckey)
        ad["concept_key"] = ckey
        rep = ad.get("rep_file")
        if not rep: continue
        key = fbid(rep)
        if not key: continue
        cat = catalog[ckey]
        blurb = ad.get("body") or ad.get("headline") or cat["proposition"][:160]
        briefs[key] = {"concept": cat["name"], "blurb": blurb,
                       "brief": cat["brief"], "demi_action": cat["demi_action"]}
    synth = {catalog[k]["name"]: {"proposition": catalog[k]["proposition"],
                                  "demi_play": catalog[k]["demi_play"]} for k in used}
    json.dump({"concepts": synth}, open(os.path.join(ddir, "concept_synthesis.json"), "w"), indent=2)
    json.dump(briefs, open(os.path.join(ddir, "briefs.json"), "w"), indent=2)
    # persist concept assignment back onto ads_raw for the digest
    json.dump(ads, open(os.path.join(ddir, "ads_raw.json"), "w"), indent=2)
    from collections import Counter
    dist = Counter(catalog[a["concept_key"]]["name"] for a in ads)
    print(f"{slug}: {len(briefs)} briefs, {len(synth)} concepts")
    for n, c in dist.most_common():
        print(f"   {c:3}  {n}")

if __name__ == "__main__":
    main(sys.argv[1])
