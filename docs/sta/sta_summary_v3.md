# STA summary: build/sta/customsa3 (custom StrongARM sense amp macro, v3 .libs)

## Macro timing model

- macro black-boxed in sta.log: no

## Per corner (setup = max paths, hold = min paths; ns)

| corner | setup WS | setup TNS | setup vio | hold WS | hold TNS | hold vio | max slew vio | max cap vio |
|---|---|---|---|---|---|---|---|---|
| max_ff_n40C_1v95 | 10.26440650417516 | 0 | 0 | 7.6419752688932485 | 0 | 0 | 0 | 8 |
| max_ss_100C_1v60 | 7.243327920255786 | 0 | 0 | 7.559427076053277 | 0 | 0 | 10 | 8 |
| max_tt_025C_1v80 | 9.38682047548855 | 0 | 0 | 7.60510875800568 | 0 | 0 | 0 | 8 |
| min_ff_n40C_1v95 | 10.294171140217953 | 0 | 0 | 7.6601669398000425 | 0 | 0 | 0 | 8 |
| min_ss_100C_1v60 | 7.312911372336727 | 0 | 0 | 7.596067101437417 | 0 | 0 | 3 | 8 |
| min_tt_025C_1v80 | 9.42860927131731 | 0 | 0 | 7.628027314595803 | 0 | 0 | 0 | 8 |
| nom_ff_n40C_1v95 | 10.277516018020696 | 0 | 0 | 7.650640337800908 | 0 | 0 | 0 | 8 |
| nom_ss_100C_1v60 | 7.2735792780863395 | 0 | 0 | 7.576729680336806 | 0 | 0 | 8 | 8 |
| nom_tt_025C_1v80 | 9.405122280522502 | 0 | 0 | 7.616008483880505 | 0 | 0 | 0 | 8 |

- overall timing__setup__ws = 7.243327920255786
- overall timing__setup__tns = 0
- overall timing__hold__ws = 7.559427076053277
- overall timing__hold__tns = 0
- overall timing__setup_vio__count = 0
- overall timing__hold_vio__count = 0

## 10 worst setup paths over all corners (234 reported paths)

| # | corner | slack (ns) | startpoint | endpoint |
|---|---|---|---|---|
| 1 | max_ss_100C_1v60 | 7.2433 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[5] (output port clocked by clk)` |
| 2 | max_ss_100C_1v60 | 7.2440 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[4] (output port clocked by clk)` |
| 3 | max_ss_100C_1v60 | 7.2458 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[7] (output port clocked by clk)` |
| 4 | max_ss_100C_1v60 | 7.2467 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[6] (output port clocked by clk)` |
| 5 | max_ss_100C_1v60 | 7.2510 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[3] (output port clocked by clk)` |
| 6 | max_ss_100C_1v60 | 7.2629 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[2] (output port clocked by clk)` |
| 7 | max_ss_100C_1v60 | 7.2650 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[0] (output port clocked by clk)` |
| 8 | nom_ss_100C_1v60 | 7.2736 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[5] (output port clocked by clk)` |
| 9 | nom_ss_100C_1v60 | 7.2743 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[4] (output port clocked by clk)` |
| 10 | nom_ss_100C_1v60 | 7.2745 MET | `mem (falling edge-triggered flip-flop clocked by clk)` | `uo_out[6] (output port clocked by clk)` |

Worst setup path in full (max_ss_100C_1v60):

```
Startpoint: mem (falling edge-triggered flip-flop clocked by clk)
Endpoint: uo_out[5] (output port clocked by clk)
Path Group: clk
Path Type: max

Fanout         Cap        Slew       Delay        Time   Description
---------------------------------------------------------------------------------------------
                                 20.000000   20.000000   clock clk (fall edge)
                                  0.000000   20.000000   clock source latency
     1    0.066595    0.285693    0.220405   20.220406 v clk (in)
                                                         clk (net)
                      0.381755    0.000000   20.220406 v mem/clk0 (tt_sram_8x32_wpr1)
     1    0.084518    0.551479    4.269289   24.489695 ^ mem/dout0[5] (tt_sram_8x32_wpr1)
                                                         uo_out[5] (net)
                      0.414812    0.016977   24.506672 ^ uo_out[5] (out)
                                             24.506672   data arrival time

                                 40.000000   40.000000   clock clk (rise edge)
                                  0.000000   40.000000   clock network delay (propagated)
                                 -0.250000   39.750000   clock uncertainty
                                  0.000000   39.750000   clock reconvergence pessimism
                                 -8.000000   31.750000   output external delay
                                             31.750000   data required time
---------------------------------------------------------------------------------------------
                                             31.750000   data required time
                                            -24.506672   data arrival time
---------------------------------------------------------------------------------------------
                                              7.243328   slack (MET)
```

## 10 worst hold paths over all corners (234 reported paths)

| # | corner | slack (ns) | startpoint | endpoint |
|---|---|---|---|---|
| 1 | max_ss_100C_1v60 | 7.5594 MET | `ui_in[3] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 2 | max_ss_100C_1v60 | 7.5611 MET | `ui_in[4] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 3 | nom_ss_100C_1v60 | 7.5767 MET | `ui_in[3] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 4 | nom_ss_100C_1v60 | 7.5784 MET | `ui_in[4] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 5 | min_ss_100C_1v60 | 7.5961 MET | `ui_in[3] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 6 | min_ss_100C_1v60 | 7.5974 MET | `ui_in[4] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 7 | max_tt_025C_1v80 | 7.6051 MET | `ui_in[3] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 8 | max_tt_025C_1v80 | 7.6062 MET | `ui_in[4] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 9 | max_ss_100C_1v60 | 7.6095 MET | `ui_in[0] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |
| 10 | nom_tt_025C_1v80 | 7.6160 MET | `ui_in[3] (input port clocked by clk)` | `mem (falling edge-triggered flip-flop clocked by clk)` |

Worst hold path in full (max_ss_100C_1v60):

```
Startpoint: ui_in[3] (input port clocked by clk)
Endpoint: mem (falling edge-triggered flip-flop clocked by clk)
Path Group: clk
Path Type: min

Fanout         Cap        Slew       Delay        Time   Description
---------------------------------------------------------------------------------------------
                                  0.000000    0.000000   clock clk (rise edge)
                                  0.000000    0.000000   clock network delay (propagated)
                                  8.000000    8.000000 v input external delay
     1    0.028608    0.125565    0.083824    8.083823 v ui_in[3] (in)
                                                         ui_in[3] (net)
                      0.167447    0.000000    8.083823 v mem/addr0[3] (tt_sram_8x32_wpr1)
                                              8.083823   data arrival time

                                  0.000000    0.000000   clock clk (rise edge)
                                  0.000000    0.000000   clock source latency
     1    0.066595    0.479401    0.355397    0.355397 ^ clk (in)
                                                         clk (net)
                      0.639693    0.000000    0.355397 ^ mem/clk0 (tt_sram_8x32_wpr1)
                                  0.250000    0.605397   clock uncertainty
                                  0.000000    0.605397   clock reconvergence pessimism
                                 -0.081000    0.524397   library hold time
                                              0.524397   data required time
---------------------------------------------------------------------------------------------
                                              0.524397   data required time
                                             -8.083823   data arrival time
---------------------------------------------------------------------------------------------
                                              7.559427   slack (MET)
```

