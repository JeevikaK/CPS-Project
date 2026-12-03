# Related Work

## Falsification of cyber-physical systems

Falsification searches the input space of a closed-loop system for a trace that
violates a formal requirement, without proving the absence of violations. Most tools
specify requirements in Signal Temporal Logic (STL) and use its quantitative
semantics: the *robustness* of a trace is a signed distance to violation, so a
search can minimize it and stop at the first negative value [Fainekos & Pappas 2009;
Donzé & Maler 2010]. S-TaLiRo [Annpureddy et al. 2011] and Breach [Donzé 2010] made
this the standard workflow for Simulink-style models. They pair robustness with
stochastic optimizers such as simulated annealing, cross-entropy and CMA-ES
[Hansen & Ostermeier 2001]. Later
work replaced the optimizer with Bayesian optimization [Deshmukh et al. 2017] or
Monte Carlo tree search [Zhang et al. 2018]. Corso et al. [2021] survey these and
other black-box safety validation methods, including adaptive stress testing,
which searches for the *most likely* failure path with reinforcement learning
[Koren et al. 2018].

Our method section follows this line. We monitor three STL requirements (collision
avoidance, minimum separation, TTC) and minimize robustness with CMA-ES. We change it
in two ways. First, we rank collisions by impact speed, because formal robustness
saturates once contact occurs. Second, we restart on stalls, in the spirit of
restart CMA-ES [Auger & Hansen 2005].

## From one counterexample to many: diversity

Classic falsification stops at the first counterexample, or returns the single most
severe one. For testing, a set of *different* failures is more useful, because each
points to a different weakness. Two ideas from evolutionary computation address
this. Novelty search rewards behaviour not seen before instead of the objective
[Lehman & Stanley 2011]. MAP-Elites keeps the best solution in each cell of a grid
of behaviour descriptors and so "illuminates" the whole space [Mouret & Clune 2015].
Our failure archive is a MAP-Elites grid over failure type, severity, friction and
sensor quality. Archive-guided CMA-ES borrows novelty
search's idea of a bonus for reaching a new cell. Its archive-seeded restarts
resemble CMA-ME [Fontaine et al. 2020], which runs CMA-ES instances from archive
members and ranks samples by how much they improve the archive.

Software testing of learning-enabled systems has adopted the same ideas.
DeepHyperion explores the feature space of deep-learning-based systems with
illumination search [Zohdinasab et al. 2021]. DeepJanus searches for the frontier
between passing and failing behaviour [Riccio & Tonella 2020]. These works measure
success by how many distinct regions are covered, as our *failure coverage* does,
rather than by the single worst robustness value.

## Search-based testing of driver assistance and automated driving

Search-based testing of advanced driver assistance systems (ADAS) is close to our
setting. Ben Abdessalem et al. tested a pedestrian-detection-based emergency
braking system with multi-objective search and surrogate models [2016], then with
learnable evolutionary algorithms that also learn decision trees describing the
critical regions of the scenario space [2018]. Their scenario parameters (vehicle
speed, pedestrian position and speed, environmental conditions) are close to ours.
AsFault generates road geometries
procedurally to make lane-keeping systems leave the lane [Gambi et al. 2019].

Scenario languages and toolkits connect such searches to simulators. Scenic
describes distributions over scenes and scenarios [Fremont et al. 2019]. VerifAI
couples Scenic with falsification and error-table analysis [Dreossi et al. 2019].
Fremont et al. [2020] carried falsified scenarios from simulation onto a test track
and compared the outcomes. That comparison is the simulation-to-reality question
that our Validation section raises for our own simulator.

## Simulators

Search needs many cheap simulations, but its conclusions only matter if failures
transfer to more faithful models. High-fidelity simulators such as CARLA
[Dosovitskiy et al. 2017] add vehicle dynamics, a tyre model, sensor rendering and
3D geometry, at the cost of seconds per run and a dedicated GPU. Like most
falsification studies we search in a fast, simple model: one simulation takes about
1.4 ms, so 30 seeds × 4 methods × 1000 simulations run in minutes. The price is
fidelity, which we discuss in Validation and Limitations.

## How this project differs

Prior AEB testing work optimizes for severity or for reaching a failure. Prior
quality-diversity testing work mostly targets image classifiers or lane keeping. We
combine them for AEB:

1. failure categories defined jointly by outcome, severity and operating
   condition, so coverage measures *different kinds* of failure;
2. a same-optimizer ablation (CMA-ES with and without the archive) that isolates the
   archive's contribution from the choice of optimizer;
3. counterfactual re-simulation that names which condition each failure needs. This
   separates where a failure occurred from why it occurred.

## References

> These references were compiled from memory. Check venues, years and page
> numbers against the publisher's page before submitting.

- Annpureddy, Y., Liu, C., Fainekos, G., Sankaranarayanan, S. (2011). S-TaLiRo: A
  tool for temporal logic falsification for hybrid systems. *TACAS 2011*, LNCS 6605.
- Auger, A., Hansen, N. (2005). A restart CMA evolution strategy with increasing
  population size. *IEEE Congress on Evolutionary Computation (CEC 2005)*.
- Ben Abdessalem, R., Nejati, S., Briand, L. C., Stifter, T. (2016). Testing
  advanced driver assistance systems using multi-objective search and neural
  networks. *ASE 2016*.
- Ben Abdessalem, R., Nejati, S., Briand, L. C., Stifter, T. (2018). Testing
  vision-based control systems using learnable evolutionary algorithms. *ICSE 2018*.
- Corso, A., Moss, R. J., Koren, M., Lee, R., Kochenderfer, M. J. (2021). A survey of
  algorithms for black-box safety validation of cyber-physical systems. *Journal of
  Artificial Intelligence Research* 72.
- Deshmukh, J., Horvat, M., Jin, X., Majumdar, R., Prabhu, V. S. (2017). Testing
  cyber-physical systems through Bayesian optimization. *ACM Transactions on
  Embedded Computing Systems* 16(5s).
- Donzé, A. (2010). Breach, a toolbox for verification and parameter synthesis of
  hybrid systems. *CAV 2010*, LNCS 6174.
- Donzé, A., Maler, O. (2010). Robust satisfaction of temporal logic over
  real-valued signals. *FORMATS 2010*, LNCS 6246.
- Dosovitskiy, A., Ros, G., Codevilla, F., López, A., Koltun, V. (2017). CARLA: An
  open urban driving simulator. *Conference on Robot Learning (CoRL 2017)*.
- Dreossi, T., Fremont, D. J., Ghosh, S., Kim, E., Ravanbakhsh, H., Vazquez-Chanlatte,
  M., Seshia, S. A. (2019). VerifAI: A toolkit for the formal design and analysis of
  artificial intelligence-based systems. *CAV 2019*.
- Fainekos, G. E., Pappas, G. J. (2009). Robustness of temporal logic specifications
  for continuous-time signals. *Theoretical Computer Science* 410(42).
- Fontaine, M. C., Togelius, J., Nikolaidis, S., Hoover, A. K. (2020). Covariance
  matrix adaptation for the rapid illumination of behavior space. *GECCO 2020*.
- Fremont, D. J., Dreossi, T., Ghosh, S., Yue, X., Sangiovanni-Vincentelli, A. L.,
  Seshia, S. A. (2019). Scenic: A language for scenario specification and scene
  generation. *PLDI 2019*.
- Fremont, D. J., Kim, E., Pant, Y. V., Seshia, S. A., et al. (2020). Formal
  scenario-based testing of autonomous vehicles: From simulation to the real world.
  *IEEE ITSC 2020*.
- Gambi, A., Mueller, M., Fraser, G. (2019). Automatically testing self-driving cars
  with search-based procedural content generation. *ISSTA 2019*.
- Hansen, N., Ostermeier, A. (2001). Completely derandomized self-adaptation in
  evolution strategies. *Evolutionary Computation* 9(2).
- Koren, M., Alsaif, S., Lee, R., Kochenderfer, M. J. (2018). Adaptive stress testing
  for autonomous vehicles. *IEEE Intelligent Vehicles Symposium (IV 2018)*.
- Lehman, J., Stanley, K. O. (2011). Abandoning objectives: Evolution through the
  search for novelty alone. *Evolutionary Computation* 19(2).
- Mouret, J.-B., Clune, J. (2015). Illuminating search spaces by mapping elites.
  arXiv:1504.04909.
- Riccio, V., Tonella, P. (2020). Model-based exploration of the frontier of
  behaviours for deep learning system testing. *ESEC/FSE 2020*.
- Zhang, Z., Ernst, G., Sedwards, S., Arcaini, P., Hasuo, I. (2018). Two-layered
  falsification of hybrid systems guided by Monte Carlo tree search. *IEEE
  Transactions on Computer-Aided Design of Integrated Circuits and Systems* 37(11).
- Zohdinasab, T., Riccio, V., Gambi, A., Tonella, P. (2021). DeepHyperion: Exploring
  the feature space of deep learning-based systems through illumination search.
  *ISSTA 2021*.
