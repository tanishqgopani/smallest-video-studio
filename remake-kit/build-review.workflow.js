// Builder + strict reviewer, up to 3 rounds. Run with the Workflow tool:
//   scriptPath: this file,  args: { root: "/abs/project", what: "a 10 s product film", reference: "ref/ref.mp4" or null, checklist: ["...", "..."] }
// The project needs SPEC.md, anim/ (the composition), tools/compare.sh and, when copying something, the reference clip. See references/reference-remake-agents.md.
export const meta = {
  name: 'build-review-film',
  description: 'Build a short film from SPEC.md, have an independent reviewer check it frame by frame, fix, repeat until approved (3 rounds at most)',
  phases: [{ title: 'Build' }, { title: 'Review' }],
}
const { root: ROOT, what = 'a short film', reference: REF = null, checklist = [] } = args
const REVIEW = { type: 'object', required: ['approved', 'score', 'changes'], properties: {
  approved: { type: 'boolean' }, score: { type: 'number', description: '0-10: does it do its job, is it polished, does it follow SPEC.md' + (REF ? ', how faithfully it copies the reference structure and motion' : '') },
  muted_test_pass: { type: 'boolean', description: 'single frames with no sound still say what the film is about' },
  changes: { type: 'array', items: { type: 'string' }, description: 'concrete fixes with times, values and positions' }, notes: { type: 'string' } } }
const BUILD = { type: 'object', required: ['summary'], properties: { summary: { type: 'string' }, open_issues: { type: 'array', items: { type: 'string' } } } }
let changes = null, last = null
const rounds = []
for (let r = 1; r <= 3; r++) {
  const brief = r === 1
    ? `Read ${ROOT}/SPEC.md and follow it exactly.${REF ? ` Map ${REF} frame by frame first.` : ''} Write anim/MAP.md (every beat with global times, positions, and what drives it), then make ONE still of the hardest frame and get it right before animating anything. Then build anim/index.html. Run tools/compare.sh after each meaningful change and LOOK at every sheet and some full-size stills.`
    : `Read ${ROOT}/SPEC.md and ${ROOT}/anim/MAP.md. An independent reviewer did NOT approve. Apply every change below (check each yourself first), re-run tools/compare.sh, look at every sheet:\n- ${changes.join('\n- ')}`
  const b = await agent(`You are building ${what} in HyperFrames. Project root: ${ROOT}. Write only inside anim/. ${brief}\nReturn a short summary and anything you could not resolve.`, { label: `build r${r}`, phase: 'Build', schema: BUILD })
  const v = await agent(`You are an independent, strict reviewer of ${what}. Project root: ${ROOT}. Read SPEC.md and anim/MAP.md. Re-run tools/compare.sh if anim/draft.mp4 is older than anim/index.html. Extract frames yourself (10 fps over the whole film, every frame around transitions) and look at them full size.
1) Muted test: from single frames with no sound, is it clear what is happening and what it is about?
2) Sync: each word or beat lands on its time in SPEC.md.
${REF ? `3) Reference: compare with ${REF} frame by frame: layout, sizes, poses, timing, easing. Its brand words, logo and colours must NOT be copied.\n` : ''}4) Taste: one focal point per frame, text readable and still once it is in, nothing cut off or touching the frame edge, no text shadows or glows, no pills, no tracked capitals, no empty or muddy frames, nothing on screen that the spec does not ask for.
${checklist.map((c, i) => `${i + 5}) ${c}`).join('\n')}
Approve only if it is ready to post (score >= 8.5) with no visual bugs. Otherwise list concrete changes. Builder summary: ${b ? b.summary : 'n/a'}`, { label: `review r${r}`, phase: 'Review', schema: REVIEW })
  rounds.push({ round: r, build: b, review: v }); last = v
  if (!v) break
  log(`round ${r}: score ${v.score}, approved ${v.approved}`)
  if (v.approved) break
  changes = v.changes
}
return { rounds, approved: !!(last && last.approved), final: last }
