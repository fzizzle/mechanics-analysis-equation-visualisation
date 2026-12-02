# Mechanics analysis equation visualisation

Some of my peers were struggling to visualise how these equations work in real life, and how they work. I thought these would help.

Interactive pages that show what the symbols in a mechanics formula mean. Each page takes one formula from a worked exercise: drag one slider, the drawing changes, and every number on the page follows.

Live site: https://concept-explorers.vercel.app

## Pages

| Course | Question | Source |
|---|---|---|
| Building Stress Analysis | What are T and M at a cut? | TD1 Exercise 1, part d |
| Building Stress Analysis | What is A·d² in the parallel-axis theorem? | TD1 Exercise 1, part b |
| Building Stress Analysis | What is y in σ = M·y / I? | TD1 Exercise 1, part e |
| Building Stress Analysis | What are S* and b in the shear stress formula? | TD1 Exercise 1, part f |
| Building Stress Analysis | Why is the prop reaction 3wL/8? | Formula book |
| Building Stress Analysis | How much of the slab does a beam carry? | TD2 Exercise 2 |
| Continuum Mechanics | What are σₙ and τ on a facet? | TD3 Exercise 5 |
| Fluid Mechanics | Why does the shear stress in a pipe grow with r? | TD3 Exercise 8 |

## How it is built

Every page in `site/` is one self-contained HTML file: inline CSS and JavaScript, SVG drawn by script, no libraries and no build step. Open any of them in a browser and it runs.

`build.py` assembles the site. It copies each explorer page from a local notes folder into `site/`, adds the navigation bar (all explorers, previous, next) and writes `site/index.html`. The pages in `site/` are the published copies, so the site can be served from that folder as it is.

```
python3 build.py
cd site && vercel deploy --prod
```
