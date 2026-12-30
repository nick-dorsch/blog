---
title: "Be careful what you vibe for"
date: 2026-05-12
tags: [AI, opinion]
image: ./media/tree.webp
---

I'm on the AI software development train like everyone else. I can't deny the
productivity boost---it's too dramatic, too undeniable at this point to avoid---but a
whole raft of new challenges is coming along for the ride, and I want to get some of my
early thoughts down.

I'm building a company, so I'm not just making weekend toys for personal use (although
I've done some of that, [too](/posts/lex/)). My career
and my reputation are on the line, I have skin in the game, so I can't just vibe and
pray that the LLM slot machine keeps delivering what I need to provide value to clients,
I need systems and guiding principles for navigating all this stuff.

This is true for enterprise data systems, which is what I specialize in, but it applies
to any project where your ass is on the line, and the efficient, reliable, maintainable
functioning of the system _actually really matters_.

I should state at the outset that I don't have decades of experience to draw from, my
career is 9 years long, and programming has only been a part of that for about 5. I
learn quickly, but I can't claim any special wisdom. 

I'm just trying to navigate responsibly. From what I've gathered, these challenges seem
shared across a range of different experience levels.

So, for whatever it's worth, I've been mentally noting my internal clench-o-meter for
the last six months while doing different kinds of work in full stack applications, and
I've crystallized some thoughts below.

## Software and the Blues

> _"It's not the notes you play, it's the notes you don't play"_
>
> --- Miles Davis (maybe)

I've been playing guitar since I was 10.

The thing about playing guitar is that once you learn to play fast, it takes about 10
more years before you finally learn to shut the fuck up.

I shut the fuck up about 3 years ago, and nowadays I play blues, funk, and a bit of jazz
and samba. Genre isn't the point, though, the point is knowing that less is usually
better.

With the guitar, your fingers kind of... babble. Certain ergonomic shapes and patterns
are the path of least resistance for your brain, so you end up repeating "licks" a lot.
The problem is that those ergonomic patterns often don't map to sounds that people
actually want to hear.

Freebird is cool, Eddie Van Halen is cool, but sometimes... you know, just... shut the
fuck up?

I think we've all just been given the Devil's hands and become facemelting shredders,
most of us without the decades of developing taste, and things are getting noisy. 

![](media/devil-went-down-to-georgia.jpg)
*People are going to _love_ hearing how fast I burn tokens with these new hands that literally everyone else has access to now! (Art by Guiliano Bròcani)*

All of a sudden there is no friction and we can all move fast in any language, on any
project. I think the earliest stage of AI psychosis is when you realise this, get
extremely excited, and immediately start taking on projects that are just wayyyyy out of
your wheelhouse, because you think you can do anything, now. 

But you do a second rate job, and just kind of... waste time, before returning to what
you know. Learn new things, sure, but it takes time to get familiar enough with a domain
to produce good work. 

Every domain crossing interloper sounds the same if all the output is LLM generated,
coaxed along with _"sounds good, let's implement"_, it's regression to the model mean.

But we still do it, producing huge amounts of code, burning billions of tokens, seeing
if anything worthwhile comes of it.

This will happen outside of software, too. It won't be long until the office is
overflowing with the HTML equivalent of Freebird at max volume on repeat, because
everyone will start realizing how little friction there is to doing it.

<div class="freebird-chaos" aria-label="Maximum volume HTML chaos">
  <style>
    .freebird-chaos {
      position: relative;
      margin: 2rem 0;
      padding: 1.25rem;
      border: 4px dashed #ff00aa;
      background:
        radial-gradient(circle at 20% 20%, #ffea00 0 10%, transparent 30%),
        radial-gradient(circle at 80% 30%, #00f0ff 0 12%, transparent 32%),
        linear-gradient(135deg, #130013, #2d001a 40%, #001b2d);
      color: #fff;
      font-family: "Impact", "Arial Black", system-ui, sans-serif;
      text-transform: uppercase;
      overflow: hidden;
      box-shadow: 0 0 20px #ff00aa, 0 0 40px #ff5e00;
      animation: ampShake 0.08s infinite alternate;
    }
    .freebird-chaos .title {
      font-size: clamp(1.4rem, 5vw, 2.8rem);
      letter-spacing: 0.12em;
      text-shadow: 0 0 8px #fff, 0 0 24px #ff4d00, 0 0 42px #ff00aa;
      animation: neonPulse 0.25s infinite alternate;
    }
    .freebird-chaos .riff {
      margin-top: 0.65rem;
      white-space: nowrap;
      overflow: hidden;
      font-size: clamp(1rem, 3.4vw, 1.6rem);
      color: #ffea00;
      text-shadow: 0 0 10px #ff7a00;
      background: none;
    }
    .freebird-chaos .riff-track {
      display: inline-flex;
      width: max-content;
      animation: soloRun 12s linear infinite;
    }
    .freebird-chaos .riff-track span {
      padding-right: 2rem;
    }
    .freebird-chaos .fire {
      margin-top: 0.8rem;
      font-size: clamp(1.2rem, 4vw, 2rem);
      filter: drop-shadow(0 0 8px #ff2a00);
      animation: fireDance 0.25s infinite steps(2);
    }
    .freebird-chaos .strobe {
      position: absolute;
      inset: 0;
      pointer-events: none;
      background: repeating-linear-gradient(
        -45deg,
        transparent 0 18px,
        rgba(255,255,255,0.11) 18px 22px
      );
      mix-blend-mode: screen;
      animation: strobeSweep 0.6s linear infinite;
    }
    @keyframes ampShake {
      from { transform: translate(0, 0) rotate(-0.2deg); }
      to   { transform: translate(1px, -1px) rotate(0.2deg); }
    }
    @keyframes neonPulse {
      from { transform: scale(1); }
      to   { transform: scale(1.03); }
    }
    @keyframes soloRun {
      from { transform: translateX(0); }
      to   { transform: translateX(-50%); }
    }
    @keyframes fireDance {
      from { transform: translateY(0) scale(1); }
      to   { transform: translateY(-2px) scale(1.05); }
    }
    @keyframes strobeSweep {
      from { transform: translateX(-30px); }
      to   { transform: translateX(30px); }
    }
  </style>
  <div class="strobe"></div>
  <div class="title">🔥 Freebird.html @ MAX VOLUME EVERYDAY 4EVA YEEEEEEEEEAAAAAAAH 🔥</div>
  <div class="riff" aria-hidden="true">
    <div class="riff-track">
      <span>DIDDLEDEDO-DIDDLEDEDO-DIDDLEDEDO • WEEEWEEWEEEWEEE • DIDDLEDEDO-DIDDLEDEDO • FACE-MELT MODE ENGAGED • DIDDLEDEDO-DIDDLEDEDO-DIDDLEDEDO • </span>
      <span>DIDDLEDEDO-DIDDLEDEDO-DIDDLEDEDO • WEEEWEEWEEEWEEE • DIDDLEDEDO-DIDDLEDEDO • FACE-MELT MODE ENGAGED • DIDDLEDEDO-DIDDLEDEDO-DIDDLEDEDO • </span>
      <span>DIDDLEDEDO-DIDDLEDEDO-DIDDLEDEDO • WEEEWEEWEEEWEEE • DIDDLEDEDO-DIDDLEDEDO • FACE-MELT MODE ENGAGED • DIDDLEDEDO-DIDDLEDEDO-DIDDLEDEDO • </span>
    </div>
  </div>
  <div class="fire">🔥🔥🔥🔥 🦅🎸🦅🎸🦅🎸🦅🎸🦅 🔥🔥🔥🔥</div>
</div>

See? Can you feel the future yet?

My point is... we probably all need to learn restraint. The best blues players know when
to flex their chops, but can still send shivers down your spine with the right four note
phrase.

Good blues playing is all about restraint, leaving space, tension and release. Play
less, feel more. It is considered. It's not automatic. It's not a stream of tokens.

The actual _feel_ of the blues is subtle in its execution and maybe not well understood
by the casual listener. It's all about micro bends up to a critical zone between the
minor and major third and seventh, all ascent, _never_ descent (that kills the effect),
vibrato, dynamics, space... subtle things that combine to tingle our souls and make us
happy to be sad, or sad to be happy... but we share the feeling, something primal, and
it feels like things will be alright.

It takes a long time to develop that subtlety, you can't really fake it. It takes
_work_.

AI let's us skip the work, if we don't want to do it... But I don't think that will go
well, in art, in music, in science or in engineering.

## The LLMs are following token streams, not your dreams

> _"They know the words but not the music."_
>
> ---Robert Hare, _Without Conscience_ (encountered in Peter Watts' _Blindsight_)

For any feature I develop, I find myself thinking that I want to implement it with as
little code as possible. The more services and unused code paths I let creep in, the
faster the code expands beyond my cognition, and I'm back at _Freebird_ again.

This has led me to favour database centric design for data workloads (avoiding
application logic in favour of views and RPCs), which I know is controversial (in the
web-dev community, at least) but for my domain it leads to less code and keeps system
understanding high. 

_No business logic in the database!_ is what I hear... but, it just works too well for
me, in my problem context, to listen.

A SQL script, even if you don't like the syntax, is a very self-contained and
well-behaved piece of logic. There is no ambiguity about the data contract coming in,
the execution plan, and the data contract coming out, because it is all internal to its
own system. The database just says _"here you go"_ or _"no can do"_, and it will work
forever once you get it right, because the system's internal contracts are so
stable.[^plan-flip]

This makes a web API, for example, a simple pass-through of the work the database is
doing. There are obviously cases where this can't work, like authentication flows, but
if I can do it, it's my favoured approach. That backend is so simple that even a human
could code it.

Compared with an application based data workload... and suddenly you have a bunch of
procedural logic, code paths, external dependencies, error handling, and data being
generated somewhere else on the network, which needs to get back to the database. That
means contending with distributed systems challenges---incomplete execution, retries,
back-off, cache invalidation---I like to avoid all that (as long as I can), because it's
just simpler.

I have the luxury of focussing on the C and A in
[CAP](https://en.wikipedia.org/wiki/CAP_theorem)[^ddia], because of the kind of problems
and scale I work at (lucky me).

My point here is... The LLM isn't giving me this without extra, careful work. You could
sneeze on your keyboard and come back 5 minutes later to a fully tested backend API
written in Python, and if you don't have strong opinions on the matter you might say
"looks good to me" and keep moving forward. That would be a huge mistake.

I'm not kidding when I say that I have generated and deleted entire web APIs from a few
of my projects, multiple times, because I let the LLM vibe, but I just didn't like the
way it was doing things.

That experience is why, if I notice I'm just accepting everything the robot is giving
me, my clench-o-meter spikes, and I [slow the fuck
down](https://mariozechner.at/posts/2026-03-25-thoughts-on-slowing-the-fuck-down/).
Because I don't have an opinion, which means I'm not ready to proceed, yet. I'll come
back when I have one.

The model knows all the words, but it can't hear your music. So slow down, or get
slopped.

## What parts of your system are slop-tolerant?

All vibes are not created equal. Different parts of your system are more or less
sensitive to the slop, and their tolerance depends on where they sit in the dependency
chain that links data storage, transformation, presentation and interaction in your
system. 

Visualize it like a tree, from roots (infrastructure, database, state) to branches
(services, user interfaces) to leaves (artifacts, plots, data presentations).

![](media/tree.webp "Tree")

### Artifacts

You can shake a few branches up in the canopy, and sure, some HTML leaves might come
loose... but who cares? Vibe your throwaway HTML docs, vibe your plots, you'd be crazy
to hand write them at this point. The rest of the tree won't notice.

### Frontend

Your frontend interface... buttons, widgets, styling... well, you can vibe it, but you
might not love the results, so taking your time is still worthwhile. A badly coded hook
might not perform well in client browsers, maybe React is rendering everything twice,
maybe there's jitter in page navigation... but that isn't all systems red, it's just not
ideal. 

Taken to an extreme, an absolute nightmare of vibe coded spaghetti for a frontend is...
bad, obviously, but it isn't armageddon. You can saw off your frontend completely and
the trunk and roots of your system can stay put. If you were in that situation, would
you try and fix the nightmare, or just start again? I know what I'd do (have done).

So your frontend is, relatively speaking, slop tolerant. Vibe away.

What about your backend?

### Backend

Your API doesn't really care about your frontend, just send the response back and
shut up, or don't, it doesn't care. If your frontend is slop, the backend has
authentication and rate limiting and CORS to protect against the worst consequences of
that.

But now there is a lot more slop exposure. What if your backend is a pile of shit? Maybe
you have several downstream services depending on it. What if you want to completely
rework the API design, six months later when you look closely at it for the first time,
and cry? Now you're chainsawing the trunk of the tree, or grafting a new trunk to it,
and it's not going to be fun. Your backend is not very slop tolerant. _Slow down and
make carefully considered choices_, do not _Freebird_ that shit.

... And your database?

### Database

_... Laaawwwwwwwwwwwwd._

If you vibe code your database schema, and your system is not so simple you could run it
out of a google sheet, you better start mentally preparing yourself for the
slop-pocalypse, because the database is your root system, and _vibes_ at that level of
stability is otherwise known as a _fucking earthquake_, my guy.

How many dead Supabase projects out there are just sitting with fully public APIs
because the vibes never included Row Level Security policies? How many live ones?
Hopefully not too many.

Zero slop tolerance.

Every table. Every column. Every constraint. Every policy. Every decision. If you are
not on top of all of it, you are asking for pain. 

If a composite unique constraint is left out or misspecified on an important table, for
example, (a tiny, one line, easy to miss mistake), and you plow ahead with data
ingestion, the rest of the system is all cooked. 

How many extra checks will downstream application logic need to run when they can't rely
on the database's internal model of how the data works? You can't trust the invariants
from the deepest roots of your system. Have fun watching your LLM committing 1,000s of
extra lines of code, working around the mistake (or maybe you're not watching).

You might say, _Nick, we just fix it up in the database, it's one migration script, it's
not a big deal._

But we're living in the vibes era... You didn't notice the mistake, that's the problem!

Play out what happens next:

1. You tell your LLM to write a new backend route
2. The LLM writes it, along with a test to verify behaviour
3. The database data is wrong, (multiple entities, route expects one) so the test fails
4. LLM thinks about how to work around it, and starts writing: 

```python
try DoingSomething.PerfectlyReasonable.ThatShouldNeverFail:
  if ('FUCKING_SLOP') in Database.EarlyHighCommitmentDecisions:
    try:
      query = f"""
        SELECT 
          your_soul
        FROM 
          purgatory
        JOIN
          the_rest_of_your_illbegotten_kind AS yibgk
          ON
            (300 lines of SQL subqueries go here)
      """

      ...

    except SlopSlopException:
      print("Slop was detected, first line of slop countermeasures failed...")

      ...

raise SlopException:
  print("Just start over, dude.")
```
... and so on, all over your backend code.

5. The next LLM learns the pattern and keeps doing this on repeat
6. _Freebird_

And do you notice this before deploying? Or are you just seeing it now?

The most _insane_, _unhinged_ shit I have ever seen LLMs do is usually surrounding the
database. I think because databases are very stateful, and LLM's understand the gravity
of making changes, they tend to _dodge_ instead of _deal_ with problems. Very relatable,
very bad during development.

If you're developing and have zero customers and zero data, they won't know that unless
you explain it, so they'll take these extremely defensive, extremely silly actions by
default. Super sensitive to vibes, super slop intolerant. Early decisions matter a lot.
So go slow.

### Infrastructure

Ok the database is important... so the infrastructure that the database is running on is
even more important. If the database is the root system, the infrastructure is the earth
itself. In this environment, an agent _can_ create
[armageddon](https://www.theguardian.com/technology/2026/apr/29/claude-ai-deletes-firm-database)
because a `terraform destroy` is basically that, for cloud infrastructure (the name is a
hint).

![](media/destroy-it.gif)
*_... Absolutely!_ (Excerpt from conversations Claude has with itself)*

I'm not sure how to think about a _low_ probability that your entire production
environment gets deleted while an agent on a cron job does some checks one morning...
other than that from a simple risk analysis perspective, don't fucking do that.

Humans have a clench-o-meter. If I'm working in a repository with terraform code in it,
and I see `make` commands called things like 

`restart-prod` 

`init-prod`

`init-prod-run-this-once-only-because-it-deletes-everything-hehe`

I get a bit nervous. I clench. Because I don't want to blow up the production
environment. Because I like my job... because I like money... because I like being
alive. Humans have skin in the game.

AI isn't burdened with these concerns. 

AI doesn't have concerns outside of 

_"next token is terr-"_

_"... and then it's -afform"_

_"and then... plan? ... apply? des? ... destroy!"_

![](media/explosion.gif "At least the LLM confessed... Which server rack was it running on again? For the court hearing.")

So... however unlikely it may be, you are just one bad turn down a dark alley in
token-town away from _fucked_ every morning when that cron job runs... maybe we should
let the humans do those checks.

Autonomous agents probably shouldn't be running on a machine with a control surface over
critical infrastructure. It would be like keeping a gerbil inside the nuclear
football---sure, it's not likely to press all the buttons in the right order to convince
the subs to launch... but can we just not do that?

I'm not a cloud guy---there are experts that can think through these things better than
me---I just know from experience that we're all susceptible to exposing ourselves to
risk when hype, KPIs, FOMO, and other corporate politics seep into our judgment.

## Don't stop vibing, though

The answer to all these challenges is most definitely not _stop using AI_. I want to
move forward with technology and remain up to date with the latest tools. But I think
the unthinking, tokenmaxxing version of AI (dark factories, agents reviewing other
agents, never looking at code) is something I still reject. Not because my ego hurts
because a robot codes faster and better than me (I'm well past that), but because I
think it genuinely invites big problems into the software engineering discipline. 

My setup is extremely barebones. I use Pi, with old models as far as I can get away with
it, I talk with the agent and I `/tree` through our plans. It works so well. I'm in
control. I can slow down, I can speed up, as I need. 

I don't need to go any faster. 

I've experienced enough AI work to start to have a sense of when to open the throttle,
and when to hit the brakes.

Maybe my attitudes are related to my belief that AI is not some kind of new really smart
person living on a GPU. AI is doing a thing that is very different to human judgement
under uncertainty with exposure to risk. These things are jittering through token-town,
and while they do an astounding job of making sense, they _don't hear the music_. 

To do responsible technical work, I think we still need to be in the studio playing
along---or at the very least, keeping an ear to the wall---with one hand on the plug,
ready to shut things down when the music starts sounding bad.

Becase these things know all the words, but they don't care about the music.

[^plan-flip]: Until a [query plan
flip](https://clerk.com/blog/2026-02-19-system-outage-postmortem) brings your platform
to a grinding halt, at least. More reason for careful consideration, not vibes.
[^ddia]: Yeah, I picked up that second edish of _Designing Data Intensive Applications_.
