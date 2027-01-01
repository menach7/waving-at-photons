---
title: Out through the wall
topic: alpha decay by tunnelling
time: 25
needs: three-ways-to-fall-apart through-the-wall
goals:
- Say what holds an alpha particle in, and how it gets out.
- Explain why a little more energy shortens the half-life enormously.
- Work out how far out the particle leaves the wall.
---

::: lead
Two kinds of nucleus throw out the same kind of particle. One waits less than a millionth of a second, the other billions of years. How?
:::

## See it

::::: two
::: fig
<div id="fig1"></div>

[Energy against distance from the middle of the nucleus. The thick line is the wall the particle meets, the dashed line its own energy. Energy is in MeV, millions of electron volts, the usual unit for one particle. The wave is a sketch: outside it is really far smaller than can be drawn. Distances are in femtometres (fm), a millionth of a millionth of a millimetre.]{.soft}
:::

::: txt
A marble in a deep bowl stays there for ever. An alpha particle in a nucleus is not quite a marble. It is also a wave, and a wave does not stop dead at a wall.

Inside, the *strong force* holds it. Just outside, that force lets go, and the other protons push it away. Between the two stands a wall. The particle knocks on it more than a thousand million million million times a second. Each time there is a tiny chance that it is found outside: *alpha decay*.

**Guess first.** Give the particle twice the energy. Will it wait half as long?

<details><summary>Check your guess</summary>

Far shorter than that. In this figure twice the energy shortens the wait by more than a million million times.

</details>

Start with thorium and move the energy.
:::
:::::

## The physics

**Too little energy.** The particle comes out with 4 to 9 MeV. The wall is some 26 to 28 MeV high. A ball could never get over it.

**A wave leaks through.** Its wave fades inside the wall but does not end. A tiny part comes out on the far side. The particle does not climb over, and it loses no energy on the way.

**Why energy matters so much.** More energy means the particle comes out nearer in. The wall it must cross is thinner, and stands less high above it. Each stretch of wall cuts the chance by a factor, and the factors multiply. So a small change in the wall is a huge change in the waiting time.

::::: two
::: fig
<div id="fig2"></div>

[Measured half-lives against energy, and what the simple model gives. The grey line is for 86 protons only, so compare each red dot with the ring of its own nucleus. The energies are worked out from the masses of the nuclei before and after.]{.soft}
:::

::: txt
**Guess first.** From the slowest dot to the fastest, by how much does the half-life change?

<details><summary>Check your guess</summary>

By about 24 powers of ten: from 14 thousand million years to under a millionth of a second.

</details>

The model is too fast. For most dots it is off by 3 to 10 times, and for polonium-210 by about 100. Over 24 powers of ten, that is close.

### Where it is used

The speck of americium in a smoke detector has a half-life of 432 years. This same wall sets it, so the source outlasts the detector many times over.
:::
:::::

## The maths

::::: two
::: txt
### 1. Where it gets out

Outside the nucleus the push on an alpha particle, with $Z$ protons left behind, costs the energy
$$V=\frac{2Zke^2}{r},\qquad ke^2=1.44\ \text{MeV fm}.$$
Let $E$ be all the energy set free; the nucleus left behind takes about 2% of it as it recoils. The particle leaves the wall where $V$ equals $E$, at $b=2Zke^2/E$. For uranium-238, with $Z=90$ left and $E=4.27$ MeV, $b=61$ fm.

### 2. The chance at one knock

The wall starts where the alpha particle and what is left behind just touch, with their middles $R=1.2\,(A^{1/3}+4^{1/3})$ fm apart, where $A$ counts the protons and neutrons left: about 9.3 fm for uranium-238. With $x=R/b$,
$$P\approx e^{-G},$$
$$\begin{aligned}G={}&\frac{2\sqrt{2mc^2E}}{\hbar c}\,b\\&\times\left[\arccos\sqrt x-\sqrt{x(1-x)}\right],\end{aligned}$$
with $\hbar c=197.3\ \text{MeV fm}$. Here $m=m_\alpha A/(A+4)$, where $m_\alpha c^2=3727$ MeV for the alpha particle. It is a little less than $m_\alpha$, since what is left recoils.
:::

::: txt
### 3. The half-life

The particle knocks once each time it crosses from one side to the other, a distance $2R$, with speed $v$:
$$T=\ln2\cdot\frac{2R/v}{P}.$$
For $v$ we let it move inside as in a well 35 MeV deep: $v=c\sqrt{2(E+35\ \text{MeV})/mc^2}$.

### 4. Model and measurement

| Nucleus | Model | Measured |
|---|---|---|
| Po-212 | 28 ns | 290 ns |
| Po-210 | 1.3 d | 138 d |
| Ra-226 | 370 y | 1600 y |
| U-238 | $1.5\times10^9$ y | $4.5\times10^9$ y |

Po is polonium, Ra radium, U uranium. A ns is a billionth of a second, d a day, y a year. The four set free 8.95, 5.41, 4.87 and 4.27 MeV, and leave the wall at 26, 44, 51 and 61 fm.
:::
:::::

### What this picture leaves out

The alpha particle is taken as ready-made inside; in truth it has to form first. The wall has a sharp inner edge, and where it is put matters a lot: 5% nearer or farther changes the half-life about 5 to 7 times. The depth of the well is a choice too, which changes the times much less. And a nucleus is not a ball with one alpha particle rattling in it.

## Say it back

Why does a nucleus whose alpha particle has less energy wait so much longer?

<details><summary>One possible answer</summary>

With less energy the particle meets a wall that is thicker and higher above it. Its wave fades over a longer stretch, and the fading multiplies, so the chance of getting out at each knock becomes enormously smaller.

</details>

::: card
An alpha particle gets out of a nucleus by tunnelling. Its wave fades in the wall but does not end. A little less energy means a thicker wall and a far longer half-life.
:::

## Check yourself

::: quiz
An alpha particle that gets out has, compared with inside,

- the same energy. => It goes through the wall without paying anything there.
- less energy, having pushed through. -> Tunnelling takes no energy from it.
- the energy of the top of the wall. -> It never goes over the top.
:::

::: quiz
Why are the half-lives of alpha decay so very different?

- the chance of tunnelling changes enormously with the wall's thickness. => A little energy moves the exit, and the chance multiplies.
- some nuclei knock far more often. -> All knock at about the same rate.
- some alpha particles are heavier. -> Every alpha particle is the same.
:::

::: quiz
A nucleus has waited a million years without decaying. The chance that it decays in the next second is

- the same as for a new one. => Each knock is a fresh try.
- larger, since it has knocked so often. -> Failed knocks leave no mark.
- smaller. -> It does not settle in either.
:::

## Try it on paper

::::: two
::: txt
**1.** An alpha particle of 6 MeV leaves a nucleus of 84 protons behind. How far from the middle does it get out?

<details><summary>Worked answer</summary>

$b=2\times84\times1.44/6=$ **40 fm**.

</details>
:::

::: txt
**2.** A wall gives one chance in $10^{15}$. A thicker one has twice the $G$. What is its chance?

<details><summary>Worked answer</summary>

$e^{-2G}=(e^{-G})^2$: the chance is squared, **one in $10^{30}$**.

</details>
:::
:::::

## Sources

- Wikipedia, [Alpha decay](https://en.wikipedia.org/wiki/Alpha_decay). Tunnelling, the wall, the knocking, and Gamow, Gurney and Condon.
- Wikipedia, isotopes of [polonium](https://en.wikipedia.org/wiki/Isotopes_of_polonium), [thorium](https://en.wikipedia.org/wiki/Isotopes_of_thorium) and [uranium](https://en.wikipedia.org/wiki/Isotopes_of_uranium), [Radon-222](https://en.wikipedia.org/wiki/Radon-222) and [Radium-226](https://en.wikipedia.org/wiki/Radium-226). The measured half-lives.
- NIST, [Atomic weights and isotopic compositions](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl). The masses, from which the energies follow.
- Wikipedia, [Americium-241](https://en.wikipedia.org/wiki/Americium-241). Its half-life.

## Go further

- **Do:** on the second figure, count how many powers of ten in half-life one MeV buys, at the slow end and at the fast end: the two are not the same. Each small mark at the left is one power of ten.
- **Next to it:** [Through the wall](../through-the-wall/index.html), where the wave is worked out exactly for a flat wall.
