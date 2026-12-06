## SIG maintainability profile: planted

lizard 1.24.3, jscpd 4.0.5; limits: SIG/TUV NORD CERT Guidance for Producers v18.1, 4 stars. Each cell is the share of code above the bound, against the 4-star limit, with the star level it earns.

| language | units | size >15/30/60 | complexity >5/10/25 | params 3+/5+/7+ | duplication | jscpd |
|---|---|---|---|---|---|---|
| php | 3 | 0.0% 5★ / 0.0% 5★ / 0.0% 5★ | 0.0% 5★ / 0.0% 5★ / 0.0% 5★ | 0.0% 5★ / 0.0% 5★ / 0.0% 5★ | 0.0% 5★ | 0.0% |

php structure (1 modules, components under `lib/Controller`): module coupling >10/20/50 0.0% 5★ / 0.0% 5★ / 0.0% 5★; component independence 100.0% not rated (min 94.5%); entanglement inputs: 0 lines between 0 components, density 0.0, violation degree 0.0.

Warning (php): all 1 modules fall into one component ((root), directory rule), so component independence and entanglement are trivial; neither is rated.

13 of 13 4-star checks met. ✗ marks a miss.

Estimated SIG maintainability rating: 5.50 to 5.50 (power mean p = -1 5.50, p = 1 5.50). An estimate: SIG publishes only the 4-star limits and no exponent.

Sub-characteristics: analysability 5.50, modifiability 5.50, testability 5.50, modularity 5.50, reusability 5.50.
Properties: duplication 5.50, unit size 5.50, unit complexity 5.50, unit interfacing 5.50, module coupling 5.50, component independence n/a, component entanglement n/a.
