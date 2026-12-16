# Online appendix: raw software output

Unedited output (Python, statsmodels) of every model reported in the bachelor's thesis *Cross-country differences in valuation multiples: firm characteristics, economic conditions, corruption and disclosure in 31 countries* (Anna Ettikh, Tallinn University of Technology, School of Business and Governance, 2026). Each extract names the table, figure or section it belongs to. The tables print the p-values with country-clustered standard errors; the p-values from the wild cluster bootstrap (9,999 draws), which decide significance for the hypotheses and the country variables, are printed in Table 8, Appendix 4 and Appendix 5 of the thesis and, as raw output, in the last two extracts below. The code that produces this output is in `Scripts/` of this repository.

## Extract 1. COUNTRY GAPS EV/Sales

Relates to Figure 3, Figure 5, Section 3.2 and Appendix 1.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.291
Model:                            OLS   Adj. R-squared:                  0.285
Method:                 Least Squares   F-statistic:                     50.40
Date:                Fri, 11 Dec 2026   Prob (F-statistic):               0.00
Time:                        11:53:39   Log-Likelihood:                -7523.6
No. Observations:                5413   AIC:                         1.514e+04
Df Residuals:                    5365   BIC:                         1.546e+04
Df Model:                          47                                         
Covariance Type:                  HC1                                         
=======================================================================================================
                                          coef    std err          z      P>|z|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.7102      0.255     18.453      0.000       4.210       5.211
C(iso3, Treatment('USA'))[T.AUS]       -0.3653      0.091     -4.025      0.000      -0.543      -0.187
C(iso3, Treatment('USA'))[T.BRA]       -0.6165      0.091     -6.770      0.000      -0.795      -0.438
C(iso3, Treatment('USA'))[T.CAN]        0.0151      0.080      0.189      0.850      -0.142       0.172
C(iso3, Treatment('USA'))[T.CHE]        0.0645      0.101      0.639      0.523      -0.134       0.263
C(iso3, Treatment('USA'))[T.CHN]       -0.2212      0.042     -5.280      0.000      -0.303      -0.139
C(iso3, Treatment('USA'))[T.DEU]       -0.7007      0.102     -6.876      0.000      -0.900      -0.501
C(iso3, Treatment('USA'))[T.DNK]       -0.3868      0.141     -2.747      0.006      -0.663      -0.111
C(iso3, Treatment('USA'))[T.ESP]       -0.5384      0.169     -3.193      0.001      -0.869      -0.208
C(iso3, Treatment('USA'))[T.FIN]       -0.5138      0.157     -3.265      0.001      -0.822      -0.205
C(iso3, Treatment('USA'))[T.FRA]       -0.4737      0.107     -4.440      0.000      -0.683      -0.265
C(iso3, Treatment('USA'))[T.GBR]       -0.2609      0.111     -2.347      0.019      -0.479      -0.043
C(iso3, Treatment('USA'))[T.GRC]       -0.7410      0.174     -4.260      0.000      -1.082      -0.400
C(iso3, Treatment('USA'))[T.HKG]       -0.5976      0.110     -5.414      0.000      -0.814      -0.381
C(iso3, Treatment('USA'))[T.IDN]       -0.7866      0.114     -6.870      0.000      -1.011      -0.562
C(iso3, Treatment('USA'))[T.IND]        0.0917      0.162      0.567      0.571      -0.225       0.409
C(iso3, Treatment('USA'))[T.IRL]       -0.0443      0.194     -0.229      0.819      -0.424       0.335
C(iso3, Treatment('USA'))[T.ISR]       -0.0501      0.125     -0.400      0.689      -0.295       0.195
C(iso3, Treatment('USA'))[T.ITA]       -0.5153      0.132     -3.897      0.000      -0.774      -0.256
C(iso3, Treatment('USA'))[T.JPN]       -0.9812      0.052    -18.722      0.000      -1.084      -0.878
C(iso3, Treatment('USA'))[T.KOR]       -0.8703      0.071    -12.174      0.000      -1.010      -0.730
C(iso3, Treatment('USA'))[T.MEX]       -0.1676      0.119     -1.410      0.158      -0.401       0.065
C(iso3, Treatment('USA'))[T.MYS]       -0.4305      0.110     -3.900      0.000      -0.647      -0.214
C(iso3, Treatment('USA'))[T.NLD]       -0.0833      0.165     -0.504      0.614      -0.407       0.241
C(iso3, Treatment('USA'))[T.NOR]       -0.2396      0.138     -1.735      0.083      -0.510       0.031
C(iso3, Treatment('USA'))[T.SAU]       -0.2285      0.097     -2.361      0.018      -0.418      -0.039
C(iso3, Treatment('USA'))[T.SGP]       -0.3675      0.150     -2.457      0.014      -0.661      -0.074
C(iso3, Treatment('USA'))[T.SWE]       -0.1551      0.122     -1.272      0.203      -0.394       0.084
C(iso3, Treatment('USA'))[T.THA]       -0.6059      0.107     -5.667      0.000      -0.815      -0.396
C(iso3, Treatment('USA'))[T.TUR]       -0.6535      0.104     -6.274      0.000      -0.858      -0.449
C(iso3, Treatment('USA'))[T.ZAF]       -0.8919      0.112     -7.944      0.000      -1.112      -0.672
C(sector)[T.Communication Services]     0.3238      0.070      4.653      0.000       0.187       0.460
C(sector)[T.Consumer Cyclical]         -0.2762      0.051     -5.468      0.000      -0.375      -0.177
C(sector)[T.Consumer Defensive]        -0.2230      0.055     -4.055      0.000      -0.331      -0.115
C(sector)[T.Energy]                    -0.0294      0.075     -0.393      0.695      -0.176       0.118
C(sector)[T.Healthcare]                 0.5696      0.057      9.962      0.000       0.458       0.682
C(sector)[T.Industrials]                0.1224      0.046      2.662      0.008       0.032       0.212
C(sector)[T.Real Estate]                0.9284      0.094      9.907      0.000       0.745       1.112
C(sector)[T.Technology]                 0.6666      0.053     12.634      0.000       0.563       0.770
C(sector)[T.Utilities]                  0.8309      0.067     12.315      0.000       0.699       0.963
size                                   -0.1882      0.011    -16.977      0.000      -0.210      -0.166
leverage                                0.7484      0.091      8.222      0.000       0.570       0.927
roa                                     1.0892      0.239      4.558      0.000       0.621       1.558
growth                                  0.6065      0.044     13.741      0.000       0.520       0.693
end_2026_05                            -0.2003      0.162     -1.234      0.217      -0.518       0.118
end_2026_07                             0.0199      0.077      0.259      0.796      -0.131       0.170
end_2026_08                            -0.3284      0.080     -4.106      0.000      -0.485      -0.172
rebuilt                                 0.1762      0.093      1.887      0.059      -0.007       0.359
==============================================================================
Omnibus:                       60.466   Durbin-Watson:                   1.893
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               93.577
Skew:                           0.099   Prob(JB):                     4.79e-21
Kurtosis:                       3.613   Cond. No.                         462.
==============================================================================
Notes:
[1] Standard Errors are heteroscedasticity robust (HC1)
```

## Extract 2. COUNTRY GAPS EV/EBITDA

Relates to Appendix 1 and Section 3.2.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.288
Model:                            OLS   Adj. R-squared:                  0.281
Method:                 Least Squares   F-statistic:                     40.25
Date:                Fri, 11 Dec 2026   Prob (F-statistic):          7.98e-307
Time:                        11:53:40   Log-Likelihood:                -5774.0
No. Observations:                5030   AIC:                         1.164e+04
Df Residuals:                    4982   BIC:                         1.196e+04
Df Model:                          47                                         
Covariance Type:                  HC1                                         
=======================================================================================================
                                          coef    std err          z      P>|z|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               6.1113      0.209     29.224      0.000       5.701       6.521
C(iso3, Treatment('USA'))[T.AUS]       -0.5854      0.075     -7.823      0.000      -0.732      -0.439
C(iso3, Treatment('USA'))[T.BRA]       -0.9019      0.074    -12.207      0.000      -1.047      -0.757
C(iso3, Treatment('USA'))[T.CAN]       -0.3288      0.053     -6.156      0.000      -0.433      -0.224
C(iso3, Treatment('USA'))[T.CHE]       -0.1156      0.074     -1.566      0.117      -0.260       0.029
C(iso3, Treatment('USA'))[T.CHN]       -0.1641      0.034     -4.846      0.000      -0.231      -0.098
C(iso3, Treatment('USA'))[T.DEU]       -0.6620      0.076     -8.672      0.000      -0.812      -0.512
C(iso3, Treatment('USA'))[T.DNK]       -0.4493      0.103     -4.373      0.000      -0.651      -0.248
C(iso3, Treatment('USA'))[T.ESP]       -0.6272      0.104     -6.050      0.000      -0.830      -0.424
C(iso3, Treatment('USA'))[T.FIN]       -0.3401      0.153     -2.222      0.026      -0.640      -0.040
C(iso3, Treatment('USA'))[T.FRA]       -0.5065      0.078     -6.488      0.000      -0.659      -0.353
C(iso3, Treatment('USA'))[T.GBR]       -0.4196      0.068     -6.140      0.000      -0.554      -0.286
C(iso3, Treatment('USA'))[T.GRC]       -0.9343      0.112     -8.337      0.000      -1.154      -0.715
C(iso3, Treatment('USA'))[T.HKG]       -0.5755      0.081     -7.073      0.000      -0.735      -0.416
C(iso3, Treatment('USA'))[T.IDN]       -0.9078      0.092     -9.901      0.000      -1.087      -0.728
C(iso3, Treatment('USA'))[T.IND]        0.0044      0.153      0.028      0.977      -0.296       0.305
C(iso3, Treatment('USA'))[T.IRL]       -0.1223      0.141     -0.866      0.386      -0.399       0.154
C(iso3, Treatment('USA'))[T.ISR]       -0.3156      0.093     -3.390      0.001      -0.498      -0.133
C(iso3, Treatment('USA'))[T.ITA]       -0.6533      0.085     -7.677      0.000      -0.820      -0.487
C(iso3, Treatment('USA'))[T.JPN]       -0.6739      0.042    -15.958      0.000      -0.757      -0.591
C(iso3, Treatment('USA'))[T.KOR]       -0.8008      0.062    -12.918      0.000      -0.922      -0.679
C(iso3, Treatment('USA'))[T.MEX]       -0.6342      0.111     -5.704      0.000      -0.852      -0.416
C(iso3, Treatment('USA'))[T.MYS]       -0.4427      0.085     -5.206      0.000      -0.609      -0.276
C(iso3, Treatment('USA'))[T.NLD]       -0.2817      0.133     -2.111      0.035      -0.543      -0.020
C(iso3, Treatment('USA'))[T.NOR]       -0.7614      0.157     -4.846      0.000      -1.069      -0.453
C(iso3, Treatment('USA'))[T.SAU]       -0.4014      0.065     -6.212      0.000      -0.528      -0.275
C(iso3, Treatment('USA'))[T.SGP]       -0.4320      0.141     -3.056      0.002      -0.709      -0.155
C(iso3, Treatment('USA'))[T.SWE]       -0.1938      0.086     -2.245      0.025      -0.363      -0.025
C(iso3, Treatment('USA'))[T.THA]       -0.6097      0.077     -7.908      0.000      -0.761      -0.459
C(iso3, Treatment('USA'))[T.TUR]       -0.8336      0.095     -8.798      0.000      -1.019      -0.648
C(iso3, Treatment('USA'))[T.ZAF]       -0.9362      0.083    -11.338      0.000      -1.098      -0.774
C(sector)[T.Communication Services]    -0.0180      0.066     -0.274      0.784      -0.147       0.111
C(sector)[T.Consumer Cyclical]         -0.0800      0.042     -1.921      0.055      -0.162       0.002
C(sector)[T.Consumer Defensive]         0.0711      0.046      1.546      0.122      -0.019       0.161
C(sector)[T.Energy]                    -0.3438      0.054     -6.320      0.000      -0.450      -0.237
C(sector)[T.Healthcare]                 0.3193      0.045      7.032      0.000       0.230       0.408
C(sector)[T.Industrials]                0.1747      0.038      4.648      0.000       0.101       0.248
C(sector)[T.Real Estate]                0.3034      0.069      4.422      0.000       0.169       0.438
C(sector)[T.Technology]                 0.6550      0.044     15.008      0.000       0.569       0.741
C(sector)[T.Utilities]                  0.0965      0.054      1.802      0.071      -0.008       0.202
size                                   -0.1539      0.009    -17.013      0.000      -0.172      -0.136
leverage                                0.3851      0.073      5.286      0.000       0.242       0.528
roa                                    -2.9743      0.236    -12.614      0.000      -3.436      -2.512
growth                                  0.4006      0.040     10.084      0.000       0.323       0.478
end_2026_05                            -0.0845      0.195     -0.432      0.666      -0.467       0.299
end_2026_07                             0.1300      0.069      1.888      0.059      -0.005       0.265
end_2026_08                            -0.0835      0.060     -1.398      0.162      -0.200       0.034
rebuilt                                 0.1864      0.066      2.805      0.005       0.056       0.317
==============================================================================
Omnibus:                      424.140   Durbin-Watson:                   1.884
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              744.746
Skew:                           0.604   Prob(JB):                    1.91e-162
Kurtosis:                       4.447   Cond. No.                         503.
==============================================================================
Notes:
[1] Standard Errors are heteroscedasticity robust (HC1)
```

## Extract 3. COUNTRY GAPS P/E

Relates to Appendix 1 and Section 3.2.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.327
Model:                            OLS   Adj. R-squared:                  0.320
Method:                 Least Squares   F-statistic:                     38.91
Date:                Fri, 11 Dec 2026   Prob (F-statistic):          1.95e-292
Time:                        11:53:42   Log-Likelihood:                -5235.9
No. Observations:                4555   AIC:                         1.057e+04
Df Residuals:                    4507   BIC:                         1.088e+04
Df Model:                          47                                         
Covariance Type:                  HC1                                         
=======================================================================================================
                                          coef    std err          z      P>|z|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               7.5389      0.226     33.411      0.000       7.097       7.981
C(iso3, Treatment('USA'))[T.AUS]       -0.3295      0.077     -4.278      0.000      -0.480      -0.179
C(iso3, Treatment('USA'))[T.BRA]       -0.7486      0.103     -7.292      0.000      -0.950      -0.547
C(iso3, Treatment('USA'))[T.CAN]       -0.1135      0.064     -1.762      0.078      -0.240       0.013
C(iso3, Treatment('USA'))[T.CHE]        0.1740      0.124      1.405      0.160      -0.069       0.417
C(iso3, Treatment('USA'))[T.CHN]       -0.1979      0.038     -5.203      0.000      -0.273      -0.123
C(iso3, Treatment('USA'))[T.DEU]       -0.5001      0.078     -6.451      0.000      -0.652      -0.348
C(iso3, Treatment('USA'))[T.DNK]       -0.5361      0.104     -5.152      0.000      -0.740      -0.332
C(iso3, Treatment('USA'))[T.ESP]       -0.5197      0.111     -4.694      0.000      -0.737      -0.303
C(iso3, Treatment('USA'))[T.FIN]       -0.1778      0.191     -0.929      0.353      -0.553       0.197
C(iso3, Treatment('USA'))[T.FRA]       -0.3644      0.095     -3.842      0.000      -0.550      -0.179
C(iso3, Treatment('USA'))[T.GBR]       -0.2531      0.084     -3.009      0.003      -0.418      -0.088
C(iso3, Treatment('USA'))[T.GRC]       -0.6366      0.231     -2.751      0.006      -1.090      -0.183
C(iso3, Treatment('USA'))[T.HKG]       -0.8976      0.068    -13.116      0.000      -1.032      -0.763
C(iso3, Treatment('USA'))[T.IDN]       -0.9665      0.104     -9.302      0.000      -1.170      -0.763
C(iso3, Treatment('USA'))[T.IND]        0.0848      0.151      0.560      0.575      -0.212       0.382
C(iso3, Treatment('USA'))[T.IRL]        0.0196      0.174      0.113      0.910      -0.321       0.360
C(iso3, Treatment('USA'))[T.ISR]       -0.2855      0.117     -2.438      0.015      -0.515      -0.056
C(iso3, Treatment('USA'))[T.ITA]       -0.4856      0.096     -5.036      0.000      -0.675      -0.297
C(iso3, Treatment('USA'))[T.JPN]       -0.8396      0.043    -19.353      0.000      -0.925      -0.755
C(iso3, Treatment('USA'))[T.KOR]       -0.8804      0.066    -13.300      0.000      -1.010      -0.751
C(iso3, Treatment('USA'))[T.MEX]       -0.4576      0.105     -4.372      0.000      -0.663      -0.252
C(iso3, Treatment('USA'))[T.MYS]       -0.4129      0.098     -4.228      0.000      -0.604      -0.222
C(iso3, Treatment('USA'))[T.NLD]       -0.2451      0.134     -1.823      0.068      -0.509       0.018
C(iso3, Treatment('USA'))[T.NOR]       -0.6523      0.115     -5.656      0.000      -0.878      -0.426
C(iso3, Treatment('USA'))[T.SAU]       -0.3741      0.096     -3.896      0.000      -0.562      -0.186
C(iso3, Treatment('USA'))[T.SGP]       -0.4881      0.137     -3.560      0.000      -0.757      -0.219
C(iso3, Treatment('USA'))[T.SWE]       -0.1277      0.098     -1.307      0.191      -0.319       0.064
C(iso3, Treatment('USA'))[T.THA]       -0.6877      0.085     -8.080      0.000      -0.855      -0.521
C(iso3, Treatment('USA'))[T.TUR]       -0.7003      0.100     -7.003      0.000      -0.896      -0.504
C(iso3, Treatment('USA'))[T.ZAF]       -0.7512      0.087     -8.585      0.000      -0.923      -0.580
C(sector)[T.Communication Services]     0.1259      0.063      2.010      0.044       0.003       0.249
C(sector)[T.Consumer Cyclical]         -0.0025      0.045     -0.055      0.956      -0.091       0.086
C(sector)[T.Consumer Defensive]         0.1011      0.048      2.127      0.033       0.008       0.194
C(sector)[T.Energy]                    -0.2024      0.064     -3.148      0.002      -0.328      -0.076
C(sector)[T.Healthcare]                 0.2371      0.046      5.178      0.000       0.147       0.327
C(sector)[T.Industrials]                0.1245      0.040      3.076      0.002       0.045       0.204
C(sector)[T.Real Estate]               -0.1719      0.082     -2.106      0.035      -0.332      -0.012
C(sector)[T.Technology]                 0.5720      0.046     12.533      0.000       0.483       0.661
C(sector)[T.Utilities]                 -0.0212      0.065     -0.328      0.743      -0.148       0.106
size                                   -0.1699      0.009    -17.917      0.000      -0.188      -0.151
leverage                               -0.2607      0.081     -3.219      0.001      -0.419      -0.102
roa                                    -6.4188      0.275    -23.373      0.000      -6.957      -5.881
growth                                  0.4153      0.043      9.710      0.000       0.331       0.499
end_2026_05                            -0.1115      0.213     -0.522      0.601      -0.530       0.307
end_2026_07                             0.0200      0.063      0.315      0.753      -0.104       0.144
end_2026_08                            -0.0474      0.066     -0.721      0.471      -0.176       0.082
rebuilt                                 0.2050      0.073      2.799      0.005       0.061       0.349
==============================================================================
Omnibus:                      613.924   Durbin-Watson:                   1.885
Prob(Omnibus):                  0.000   Jarque-Bera (JB):             1046.664
Skew:                           0.900   Prob(JB):                    5.25e-228
Kurtosis:                       4.509   Cond. No.                         499.
==============================================================================
Notes:
[1] Standard Errors are heteroscedasticity robust (HC1)
```

## Extract 4. EV/Sales - M1

Relates to Table 7 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.219
Model:                            OLS   Adj. R-squared:                  0.216
Method:                 Least Squares   F-statistic:                     580.9
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.73e-33
Time:                        10:44:06   Log-Likelihood:                -7786.1
No. Observations:                5413   AIC:                         1.561e+04
Df Residuals:                    5395   BIC:                         1.573e+04
Df Model:                          17                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.3730      1.981      1.703      0.099      -0.673       7.419
C(sector)[T.Communication Services]     0.3009      0.115      2.613      0.014       0.066       0.536
C(sector)[T.Consumer Cyclical]         -0.3333      0.087     -3.839      0.001      -0.511      -0.156
C(sector)[T.Consumer Defensive]        -0.2720      0.121     -2.242      0.032      -0.520      -0.024
C(sector)[T.Energy]                     0.0287      0.094      0.306      0.761      -0.163       0.220
C(sector)[T.Healthcare]                 0.6316      0.075      8.464      0.000       0.479       0.784
C(sector)[T.Industrials]                0.0851      0.094      0.904      0.373      -0.107       0.278
C(sector)[T.Real Estate]                0.8449      0.161      5.257      0.000       0.517       1.173
C(sector)[T.Technology]                 0.7379      0.106      6.961      0.000       0.521       0.954
C(sector)[T.Utilities]                  0.7697      0.114      6.729      0.000       0.536       1.003
size                                   -0.1454      0.088     -1.650      0.109      -0.325       0.035
leverage                                0.9223      0.088     10.464      0.000       0.742       1.102
roa                                     1.0961      0.283      3.876      0.001       0.519       1.673
growth                                  0.6184      0.084      7.369      0.000       0.447       0.790
end_2026_05                            -0.0166      0.206     -0.081      0.936      -0.437       0.404
end_2026_07                             0.1866      0.169      1.104      0.279      -0.159       0.532
end_2026_08                            -0.5620      0.194     -2.900      0.007      -0.958      -0.166
rebuilt                                 0.4184      0.112      3.745      0.001       0.190       0.647
==============================================================================
Omnibus:                       32.026   Durbin-Watson:                   1.879
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               44.457
Skew:                           0.056   Prob(JB):                     2.22e-10
Kurtosis:                       3.430   Cond. No.                         453.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 5. EV/Sales - M2

Relates to Table 7 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.254
Model:                            OLS   Adj. R-squared:                  0.251
Method:                 Least Squares   F-statistic:                     835.4
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           8.15e-36
Time:                        10:44:06   Log-Likelihood:                -7662.0
No. Observations:                5413   AIC:                         1.537e+04
Df Residuals:                    5392   BIC:                         1.550e+04
Df Model:                          20                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.6385      1.860      1.418      0.166      -1.161       6.438
C(sector)[T.Communication Services]     0.3372      0.111      3.046      0.005       0.111       0.563
C(sector)[T.Consumer Cyclical]         -0.2864      0.094     -3.053      0.005      -0.478      -0.095
C(sector)[T.Consumer Defensive]        -0.2297      0.123     -1.862      0.072      -0.482       0.022
C(sector)[T.Energy]                     0.0371      0.098      0.380      0.707      -0.162       0.236
C(sector)[T.Healthcare]                 0.6232      0.080      7.833      0.000       0.461       0.786
C(sector)[T.Industrials]                0.1102      0.087      1.269      0.214      -0.067       0.288
C(sector)[T.Real Estate]                0.8705      0.153      5.678      0.000       0.557       1.184
C(sector)[T.Technology]                 0.7172      0.112      6.418      0.000       0.489       0.945
C(sector)[T.Utilities]                  0.8026      0.113      7.092      0.000       0.571       1.034
size                                   -0.1567      0.085     -1.837      0.076      -0.331       0.017
leverage                                0.9905      0.103      9.581      0.000       0.779       1.202
roa                                     1.2112      0.326      3.716      0.001       0.546       1.877
growth                                  0.6195      0.082      7.528      0.000       0.451       0.788
end_2026_05                            -0.0338      0.181     -0.187      0.853      -0.403       0.335
end_2026_07                             0.2072      0.148      1.397      0.173      -0.096       0.510
end_2026_08                            -0.3831      0.087     -4.406      0.000      -0.561      -0.206
rebuilt                                 0.4648      0.158      2.936      0.006       0.141       0.788
corruption_avg5                         0.2561      0.085      2.997      0.005       0.082       0.431
growth_avg5                             0.2034      0.046      4.405      0.000       0.109       0.298
inflation_avg5                         -0.0044      0.004     -1.050      0.302      -0.013       0.004
==============================================================================
Omnibus:                       47.332   Durbin-Watson:                   1.854
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               71.209
Skew:                           0.071   Prob(JB):                     3.44e-16
Kurtosis:                       3.544   Cond. No.                         467.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 6. EV/Sales - M3

Relates to Table 7 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.268
Model:                            OLS   Adj. R-squared:                  0.265
Method:                 Least Squares   F-statistic:                     2308.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.54e-42
Time:                        10:44:06   Log-Likelihood:                -7610.3
No. Observations:                5413   AIC:                         1.526e+04
Df Residuals:                    5391   BIC:                         1.541e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.4336      1.724     -0.252      0.803      -3.954       3.087
C(sector)[T.Communication Services]     0.3065      0.099      3.094      0.004       0.104       0.509
C(sector)[T.Consumer Cyclical]         -0.3089      0.093     -3.322      0.002      -0.499      -0.119
C(sector)[T.Consumer Defensive]        -0.2475      0.121     -2.049      0.049      -0.494      -0.001
C(sector)[T.Energy]                     0.0147      0.098      0.150      0.882      -0.186       0.216
C(sector)[T.Healthcare]                 0.5625      0.083      6.803      0.000       0.394       0.731
C(sector)[T.Industrials]                0.0914      0.085      1.076      0.291      -0.082       0.265
C(sector)[T.Real Estate]                0.9023      0.137      6.571      0.000       0.622       1.183
C(sector)[T.Technology]                 0.6571      0.107      6.127      0.000       0.438       0.876
C(sector)[T.Utilities]                  0.7931      0.111      7.144      0.000       0.566       1.020
size                                   -0.1741      0.080     -2.187      0.037      -0.337      -0.012
leverage                                0.8417      0.149      5.656      0.000       0.538       1.146
roa                                     1.1951      0.340      3.518      0.001       0.501       1.889
growth                                  0.6028      0.074      8.102      0.000       0.451       0.755
end_2026_05                            -0.1222      0.207     -0.591      0.559      -0.544       0.300
end_2026_07                             0.0977      0.122      0.802      0.429      -0.151       0.346
end_2026_08                            -0.3613      0.072     -5.009      0.000      -0.509      -0.214
rebuilt                                 0.2863      0.151      1.895      0.068      -0.022       0.595
corruption_avg5                        -0.1336      0.122     -1.096      0.282      -0.383       0.115
growth_avg5                             0.1895      0.041      4.653      0.000       0.106       0.273
inflation_avg5                         -0.0110      0.003     -4.169      0.000      -0.016      -0.006
ln_gdppc_avg5                           0.3786      0.091      4.171      0.000       0.193       0.564
==============================================================================
Omnibus:                       45.904   Durbin-Watson:                   1.879
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               69.651
Skew:                           0.060   Prob(JB):                     7.51e-16
Kurtosis:                       3.543   Cond. No.                         704.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 7. EV/Sales - M4

Relates to Table 7 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.269
Model:                            OLS   Adj. R-squared:                  0.266
Method:                 Least Squares   F-statistic:                     2221.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           2.15e-42
Time:                        10:44:07   Log-Likelihood:                -7606.0
No. Observations:                5413   AIC:                         1.526e+04
Df Residuals:                    5390   BIC:                         1.541e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.0603      1.790      0.034      0.973      -3.596       3.717
C(sector)[T.Communication Services]     0.3031      0.100      3.046      0.005       0.100       0.506
C(sector)[T.Consumer Cyclical]         -0.3112      0.093     -3.336      0.002      -0.502      -0.121
C(sector)[T.Consumer Defensive]        -0.2503      0.121     -2.070      0.047      -0.497      -0.003
C(sector)[T.Energy]                     0.0160      0.097      0.164      0.871      -0.183       0.215
C(sector)[T.Healthcare]                 0.5558      0.083      6.723      0.000       0.387       0.725
C(sector)[T.Industrials]                0.0898      0.085      1.053      0.301      -0.084       0.264
C(sector)[T.Real Estate]                0.8970      0.139      6.475      0.000       0.614       1.180
C(sector)[T.Technology]                 0.6535      0.108      6.042      0.000       0.433       0.874
C(sector)[T.Utilities]                  0.7940      0.111      7.124      0.000       0.566       1.022
size                                   -0.1751      0.080     -2.201      0.036      -0.338      -0.013
leverage                                0.8233      0.147      5.618      0.000       0.524       1.123
roa                                     1.1677      0.338      3.457      0.002       0.478       1.857
growth                                  0.6027      0.074      8.123      0.000       0.451       0.754
end_2026_05                            -0.1155      0.211     -0.546      0.589      -0.547       0.316
end_2026_07                             0.1038      0.120      0.864      0.395      -0.142       0.349
end_2026_08                            -0.3576      0.072     -4.947      0.000      -0.505      -0.210
rebuilt                                 0.2894      0.152      1.906      0.066      -0.021       0.600
corruption_avg5                        -0.1275      0.121     -1.055      0.300      -0.374       0.119
growth_avg5                             0.2080      0.045      4.674      0.000       0.117       0.299
inflation_avg5                         -0.0119      0.003     -4.511      0.000      -0.017      -0.007
ln_gdppc_avg5                           0.3535      0.090      3.930      0.000       0.170       0.537
disclosure_last                        -0.0332      0.015     -2.272      0.030      -0.063      -0.003
==============================================================================
Omnibus:                       47.860   Durbin-Watson:                   1.877
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               72.552
Skew:                           0.069   Prob(JB):                     1.76e-16
Kurtosis:                       3.550   Cond. No.                         812.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 8. EV/Sales - M5

Relates to Table 7 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.329
Model:                            OLS   Adj. R-squared:                  0.321
Method:                 Least Squares   F-statistic:                     535.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           8.44e-33
Time:                        10:44:07   Log-Likelihood:                -5190.4
No. Observations:                3972   AIC:                         1.048e+04
Df Residuals:                    3922   BIC:                         1.080e+04
Df Model:                          49                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.8375      1.060      4.564      0.000       2.673       7.002
C(sector)[T.Communication Services]     0.1110      0.098      1.131      0.267      -0.089       0.312
C(sector)[T.Consumer Cyclical]         -0.5447      0.082     -6.634      0.000      -0.712      -0.377
C(sector)[T.Consumer Defensive]        -0.4026      0.097     -4.136      0.000      -0.601      -0.204
C(sector)[T.Energy]                    -0.1942      0.069     -2.796      0.009      -0.336      -0.052
C(sector)[T.Healthcare]                 0.2797      0.073      3.811      0.001       0.130       0.430
C(sector)[T.Industrials]               -0.0321      0.079     -0.405      0.688      -0.194       0.130
C(sector)[T.Real Estate]                0.6187      0.183      3.383      0.002       0.245       0.992
C(sector)[T.Technology]                 0.4606      0.081      5.701      0.000       0.296       0.626
C(sector)[T.Utilities]                  0.7667      0.104      7.378      0.000       0.554       0.979
C(iso3)[T.BRA]                         -0.2169      0.059     -3.685      0.001      -0.337      -0.097
C(iso3)[T.CAN]                          0.3471      0.069      5.031      0.000       0.206       0.488
C(iso3)[T.CHE]                          0.5384      0.073      7.411      0.000       0.390       0.687
C(iso3)[T.CHN]                          0.3922      0.031     12.768      0.000       0.329       0.455
C(iso3)[T.DEU]                         -0.2197      0.074     -2.981      0.006      -0.370      -0.069
C(iso3)[T.DNK]                          0.1509      0.043      3.477      0.002       0.062       0.240
C(iso3)[T.ESP]                         -0.1926      0.089     -2.164      0.039      -0.374      -0.011
C(iso3)[T.FIN]                         -0.0427      0.047     -0.915      0.367      -0.138       0.053
C(iso3)[T.FRA]                         -0.0077      0.101     -0.076      0.940      -0.214       0.199
C(iso3)[T.GBR]                          0.1069      0.078      1.377      0.179      -0.052       0.265
C(iso3)[T.GRC]                         -0.0419      0.037     -1.133      0.266      -0.117       0.034
C(iso3)[T.HKG]                          0.1270      0.093      1.362      0.183      -0.063       0.318
C(iso3)[T.IDN]                         -0.4473      0.036    -12.594      0.000      -0.520      -0.375
C(iso3)[T.IND]                          0.4987      0.061      8.121      0.000       0.373       0.624
C(iso3)[T.IRL]                          0.3351      0.129      2.592      0.015       0.071       0.599
C(iso3)[T.ISR]                          0.6652      0.042     15.855      0.000       0.580       0.751
C(iso3)[T.ITA]                         -0.0447      0.071     -0.632      0.532      -0.189       0.100
C(iso3)[T.JPN]                         -0.0480      0.028     -1.697      0.100      -0.106       0.010
C(iso3)[T.KOR]                         -0.4716      0.028    -16.664      0.000      -0.529      -0.414
C(iso3)[T.MEX]                          0.2378      0.072      3.307      0.002       0.091       0.385
C(iso3)[T.MYS]                         -0.0598      0.024     -2.530      0.017      -0.108      -0.012
C(iso3)[T.NLD]                          0.2912      0.088      3.299      0.003       0.111       0.471
C(iso3)[T.NOR]                          0.2321      0.034      6.911      0.000       0.163       0.301
C(iso3)[T.SAU]                          0.3031      0.036      8.367      0.000       0.229       0.377
C(iso3)[T.SGP]                          0.1575      0.044      3.578      0.001       0.068       0.247
C(iso3)[T.SWE]                          0.3096      0.043      7.247      0.000       0.222       0.397
C(iso3)[T.THA]                         -0.2840      0.044     -6.486      0.000      -0.373      -0.195
C(iso3)[T.TUR]                         -0.2850      0.019    -14.849      0.000      -0.324      -0.246
C(iso3)[T.USA]                          0.3670      0.075      4.866      0.000       0.213       0.521
C(iso3)[T.ZAF]                         -0.3048      0.044     -6.993      0.000      -0.394      -0.216
size                                   -0.2440      0.043     -5.703      0.000      -0.331      -0.157
leverage                                0.7207      0.141      5.110      0.000       0.433       1.009
roa                                     1.1588      0.327      3.541      0.001       0.490       1.827
growth                                  0.6816      0.052     13.014      0.000       0.575       0.789
end_2026_05                            -0.1432      0.262     -0.546      0.589      -0.679       0.393
end_2026_07                            -0.0352      0.085     -0.414      0.682      -0.209       0.139
end_2026_08                            -0.2633      0.037     -7.193      0.000      -0.338      -0.189
rebuilt                                 0.1535      0.068      2.267      0.031       0.015       0.292
ln_analysts                             0.3800      0.093      4.093      0.000       0.190       0.570
ln_dispersion                          -0.0191      0.045     -0.421      0.677      -0.112       0.074
==============================================================================
Omnibus:                       93.820   Durbin-Watson:                   1.914
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              196.499
Skew:                           0.111   Prob(JB):                     2.14e-43
Kurtosis:                       4.067   Cond. No.                         705.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 9. EV/Sales - M3 residual corruption

Relates to Section 3.2, what is left of corruption after income.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.268
Model:                            OLS   Adj. R-squared:                  0.265
Method:                 Least Squares   F-statistic:                     2308.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.54e-42
Time:                        10:44:07   Log-Likelihood:                -7610.3
No. Observations:                5413   AIC:                         1.526e+04
Df Residuals:                    5391   BIC:                         1.541e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.6165      1.660      0.371      0.713      -2.774       4.007
C(sector)[T.Communication Services]     0.3065      0.099      3.094      0.004       0.104       0.509
C(sector)[T.Consumer Cyclical]         -0.3089      0.093     -3.322      0.002      -0.499      -0.119
C(sector)[T.Consumer Defensive]        -0.2475      0.121     -2.049      0.049      -0.494      -0.001
C(sector)[T.Energy]                     0.0147      0.098      0.150      0.882      -0.186       0.216
C(sector)[T.Healthcare]                 0.5625      0.083      6.803      0.000       0.394       0.731
C(sector)[T.Industrials]                0.0914      0.085      1.076      0.291      -0.082       0.265
C(sector)[T.Real Estate]                0.9023      0.137      6.571      0.000       0.622       1.183
C(sector)[T.Technology]                 0.6571      0.107      6.127      0.000       0.438       0.876
C(sector)[T.Utilities]                  0.7931      0.111      7.144      0.000       0.566       1.020
size                                   -0.1741      0.080     -2.187      0.037      -0.337      -0.012
leverage                                0.8417      0.149      5.656      0.000       0.538       1.146
roa                                     1.1951      0.340      3.518      0.001       0.501       1.889
growth                                  0.6028      0.074      8.102      0.000       0.451       0.755
end_2026_05                            -0.1222      0.207     -0.591      0.559      -0.544       0.300
end_2026_07                             0.0977      0.122      0.802      0.429      -0.151       0.346
end_2026_08                            -0.3613      0.072     -5.009      0.000      -0.509      -0.214
rebuilt                                 0.2863      0.151      1.895      0.068      -0.022       0.595
corruption_residual                    -0.1336      0.122     -1.096      0.282      -0.383       0.115
growth_avg5                             0.1895      0.041      4.653      0.000       0.106       0.273
inflation_avg5                         -0.0110      0.003     -4.169      0.000      -0.016      -0.006
ln_gdppc_avg5                           0.2649      0.068      3.912      0.000       0.127       0.403
==============================================================================
Omnibus:                       45.904   Durbin-Watson:                   1.879
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               69.651
Skew:                           0.060   Prob(JB):                     7.51e-16
Kurtosis:                       3.543   Cond. No.                         618.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 10. EV/EBITDA - M1

Relates to Appendix 2 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.193
Model:                            OLS   Adj. R-squared:                  0.190
Method:                 Least Squares   F-statistic:                     166.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.75e-25
Time:                        10:44:08   Log-Likelihood:                -6087.8
No. Observations:                5030   AIC:                         1.221e+04
Df Residuals:                    5012   BIC:                         1.233e+04
Df Model:                          17                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.8798      1.734      2.814      0.009       1.339       8.421
C(sector)[T.Communication Services]    -0.0422      0.100     -0.423      0.675      -0.246       0.162
C(sector)[T.Consumer Cyclical]         -0.1007      0.089     -1.131      0.267      -0.283       0.081
C(sector)[T.Consumer Defensive]         0.0229      0.050      0.463      0.647      -0.078       0.124
C(sector)[T.Energy]                    -0.3425      0.056     -6.159      0.000      -0.456      -0.229
C(sector)[T.Healthcare]                 0.3927      0.091      4.306      0.000       0.206       0.579
C(sector)[T.Industrials]                0.1711      0.056      3.038      0.005       0.056       0.286
C(sector)[T.Real Estate]                0.2019      0.089      2.261      0.031       0.020       0.384
C(sector)[T.Technology]                 0.7558      0.110      6.895      0.000       0.532       0.980
C(sector)[T.Utilities]                  0.0482      0.078      0.616      0.543      -0.112       0.208
size                                   -0.1155      0.072     -1.598      0.121      -0.263       0.032
leverage                                0.4425      0.129      3.437      0.002       0.180       0.705
roa                                    -2.8380      1.148     -2.473      0.019      -5.182      -0.494
growth                                  0.3792      0.049      7.743      0.000       0.279       0.479
end_2026_05                             0.1446      0.195      0.741      0.464      -0.254       0.543
end_2026_07                             0.2772      0.102      2.711      0.011       0.068       0.486
end_2026_08                            -0.1775      0.109     -1.632      0.113      -0.400       0.045
rebuilt                                 0.4048      0.084      4.807      0.000       0.233       0.577
==============================================================================
Omnibus:                      323.976   Durbin-Watson:                   1.882
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              521.576
Skew:                           0.514   Prob(JB):                    5.51e-114
Kurtosis:                       4.196   Cond. No.                         500.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 11. EV/EBITDA - M2

Relates to Appendix 2 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.236
Model:                            OLS   Adj. R-squared:                  0.233
Method:                 Least Squares   F-statistic:                     219.3
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.75e-27
Time:                        10:44:08   Log-Likelihood:                -5950.1
No. Observations:                5030   AIC:                         1.194e+04
Df Residuals:                    5009   BIC:                         1.208e+04
Df Model:                          20                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.3902      1.567      2.801      0.009       1.189       7.591
C(sector)[T.Communication Services]    -0.0122      0.101     -0.121      0.904      -0.218       0.194
C(sector)[T.Consumer Cyclical]         -0.0610      0.082     -0.748      0.460      -0.228       0.106
C(sector)[T.Consumer Defensive]         0.0600      0.051      1.171      0.251      -0.045       0.165
C(sector)[T.Energy]                    -0.3345      0.055     -6.072      0.000      -0.447      -0.222
C(sector)[T.Healthcare]                 0.3804      0.088      4.322      0.000       0.201       0.560
C(sector)[T.Industrials]                0.1914      0.046      4.123      0.000       0.097       0.286
C(sector)[T.Real Estate]                0.2264      0.080      2.835      0.008       0.063       0.390
C(sector)[T.Technology]                 0.7389      0.113      6.542      0.000       0.508       0.970
C(sector)[T.Utilities]                  0.0836      0.079      1.064      0.296      -0.077       0.244
size                                   -0.1268      0.070     -1.819      0.079      -0.269       0.016
leverage                                0.5208      0.109      4.772      0.000       0.298       0.744
roa                                    -2.7709      0.967     -2.866      0.008      -4.745      -0.796
growth                                  0.3742      0.053      7.108      0.000       0.267       0.482
end_2026_05                             0.1154      0.178      0.649      0.522      -0.248       0.479
end_2026_07                             0.3073      0.094      3.275      0.003       0.116       0.499
end_2026_08                            -0.0262      0.057     -0.456      0.651      -0.144       0.091
rebuilt                                 0.4607      0.130      3.544      0.001       0.195       0.726
corruption_avg5                         0.1843      0.069      2.657      0.013       0.043       0.326
growth_avg5                             0.1604      0.029      5.554      0.000       0.101       0.219
inflation_avg5                         -0.0110      0.003     -3.329      0.002      -0.018      -0.004
==============================================================================
Omnibus:                      356.502   Durbin-Watson:                   1.844
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              592.312
Skew:                           0.543   Prob(JB):                    2.41e-129
Kurtosis:                       4.283   Cond. No.                         514.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 12. EV/EBITDA - M3

Relates to Appendix 2 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.252
Model:                            OLS   Adj. R-squared:                  0.249
Method:                 Least Squares   F-statistic:                     112.8
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.32e-23
Time:                        10:44:08   Log-Likelihood:                -5896.4
No. Observations:                5030   AIC:                         1.184e+04
Df Residuals:                    5008   BIC:                         1.198e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               1.8585      1.746      1.064      0.296      -1.707       5.424
C(sector)[T.Communication Services]    -0.0355      0.091     -0.389      0.700      -0.222       0.151
C(sector)[T.Consumer Cyclical]         -0.0802      0.074     -1.078      0.289      -0.232       0.072
C(sector)[T.Consumer Defensive]         0.0480      0.048      0.996      0.327      -0.050       0.146
C(sector)[T.Energy]                    -0.3543      0.067     -5.279      0.000      -0.491      -0.217
C(sector)[T.Healthcare]                 0.3392      0.070      4.849      0.000       0.196       0.482
C(sector)[T.Industrials]                0.1764      0.039      4.508      0.000       0.097       0.256
C(sector)[T.Real Estate]                0.2498      0.083      2.997      0.005       0.080       0.420
C(sector)[T.Technology]                 0.6909      0.119      5.805      0.000       0.448       0.934
C(sector)[T.Utilities]                  0.0763      0.074      1.027      0.313      -0.075       0.228
size                                   -0.1424      0.064     -2.235      0.033      -0.272      -0.012
leverage                                0.3856      0.171      2.258      0.031       0.037       0.734
roa                                    -2.9332      0.928     -3.161      0.004      -4.828      -1.038
growth                                  0.3707      0.053      6.937      0.000       0.262       0.480
end_2026_05                             0.0247      0.203      0.122      0.904      -0.389       0.439
end_2026_07                             0.2265      0.073      3.094      0.004       0.077       0.376
end_2026_08                            -0.0069      0.062     -0.111      0.912      -0.134       0.120
rebuilt                                 0.3169      0.140      2.257      0.031       0.030       0.604
corruption_avg5                        -0.1386      0.133     -1.040      0.307      -0.411       0.134
growth_avg5                             0.1482      0.033      4.530      0.000       0.081       0.215
inflation_avg5                         -0.0164      0.003     -5.551      0.000      -0.022      -0.010
ln_gdppc_avg5                           0.3159      0.124      2.538      0.017       0.062       0.570
==============================================================================
Omnibus:                      348.615   Durbin-Watson:                   1.871
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              584.108
Skew:                           0.531   Prob(JB):                    1.45e-127
Kurtosis:                       4.288   Cond. No.                         703.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 13. EV/EBITDA - M4

Relates to Appendix 2 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.252
Model:                            OLS   Adj. R-squared:                  0.249
Method:                 Least Squares   F-statistic:                     122.9
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.19e-23
Time:                        10:44:08   Log-Likelihood:                -5896.0
No. Observations:                5030   AIC:                         1.184e+04
Df Residuals:                    5007   BIC:                         1.199e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               1.9780      1.813      1.091      0.284      -1.724       5.680
C(sector)[T.Communication Services]    -0.0364      0.092     -0.396      0.695      -0.224       0.151
C(sector)[T.Consumer Cyclical]         -0.0807      0.075     -1.082      0.288      -0.233       0.072
C(sector)[T.Consumer Defensive]         0.0473      0.048      0.981      0.335      -0.051       0.146
C(sector)[T.Energy]                    -0.3537      0.067     -5.277      0.000      -0.491      -0.217
C(sector)[T.Healthcare]                 0.3378      0.070      4.826      0.000       0.195       0.481
C(sector)[T.Industrials]                0.1760      0.039      4.520      0.000       0.096       0.256
C(sector)[T.Real Estate]                0.2479      0.083      2.980      0.006       0.078       0.418
C(sector)[T.Technology]                 0.6901      0.119      5.801      0.000       0.447       0.933
C(sector)[T.Utilities]                  0.0765      0.074      1.036      0.308      -0.074       0.227
size                                   -0.1426      0.064     -2.238      0.033      -0.273      -0.012
leverage                                0.3811      0.167      2.282      0.030       0.040       0.722
roa                                    -2.9428      0.930     -3.166      0.004      -4.841      -1.044
growth                                  0.3709      0.053      6.940      0.000       0.262       0.480
end_2026_05                             0.0269      0.205      0.131      0.897      -0.391       0.445
end_2026_07                             0.2283      0.074      3.091      0.004       0.077       0.379
end_2026_08                            -0.0060      0.062     -0.097      0.923      -0.133       0.121
rebuilt                                 0.3178      0.141      2.254      0.032       0.030       0.606
corruption_avg5                        -0.1371      0.133     -1.028      0.312      -0.409       0.135
growth_avg5                             0.1527      0.036      4.275      0.000       0.080       0.226
inflation_avg5                         -0.0166      0.003     -5.478      0.000      -0.023      -0.010
ln_gdppc_avg5                           0.3100      0.126      2.464      0.020       0.053       0.567
disclosure_last                        -0.0080      0.018     -0.448      0.657      -0.045       0.029
==============================================================================
Omnibus:                      350.248   Durbin-Watson:                   1.870
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              586.836
Skew:                           0.533   Prob(JB):                    3.72e-128
Kurtosis:                       4.289   Cond. No.                         810.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 14. EV/EBITDA - M5

Relates to Appendix 2 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.318
Model:                            OLS   Adj. R-squared:                  0.309
Method:                 Least Squares   F-statistic:                     136.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.77e-24
Time:                        10:44:09   Log-Likelihood:                -3932.4
No. Observations:                3739   AIC:                             7965.
Df Residuals:                    3689   BIC:                             8276.
Df Model:                          49                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               5.8293      0.721      8.086      0.000       4.357       7.302
C(sector)[T.Communication Services]    -0.1423      0.094     -1.510      0.142      -0.335       0.050
C(sector)[T.Consumer Cyclical]         -0.1901      0.079     -2.392      0.023      -0.352      -0.028
C(sector)[T.Consumer Defensive]        -0.0100      0.047     -0.212      0.834      -0.107       0.087
C(sector)[T.Energy]                    -0.4059      0.086     -4.730      0.000      -0.581      -0.231
C(sector)[T.Healthcare]                 0.2036      0.077      2.650      0.013       0.047       0.360
C(sector)[T.Industrials]                0.1572      0.051      3.107      0.004       0.054       0.261
C(sector)[T.Real Estate]                0.2619      0.116      2.253      0.032       0.025       0.499
C(sector)[T.Technology]                 0.5405      0.113      4.778      0.000       0.309       0.771
C(sector)[T.Utilities]                  0.1211      0.063      1.924      0.064      -0.007       0.250
C(iso3)[T.BRA]                         -0.3071      0.043     -7.097      0.000      -0.395      -0.219
C(iso3)[T.CAN]                          0.2703      0.039      6.902      0.000       0.190       0.350
C(iso3)[T.CHE]                          0.5300      0.049     10.748      0.000       0.429       0.631
C(iso3)[T.CHN]                          0.5892      0.038     15.599      0.000       0.512       0.666
C(iso3)[T.DEU]                          0.0041      0.035      0.119      0.906      -0.067       0.075
C(iso3)[T.DNK]                          0.2045      0.047      4.360      0.000       0.109       0.300
C(iso3)[T.ESP]                         -0.0642      0.058     -1.099      0.281      -0.183       0.055
C(iso3)[T.FIN]                          0.3108      0.023     13.420      0.000       0.264       0.358
C(iso3)[T.FRA]                          0.1449      0.050      2.871      0.007       0.042       0.248
C(iso3)[T.GBR]                          0.1685      0.048      3.496      0.001       0.070       0.267
C(iso3)[T.GRC]                          0.0017      0.045      0.039      0.969      -0.089       0.093
C(iso3)[T.HKG]                          0.2248      0.050      4.537      0.000       0.124       0.326
C(iso3)[T.IDN]                         -0.3399      0.021    -16.009      0.000      -0.383      -0.296
C(iso3)[T.IND]                          0.5720      0.074      7.696      0.000       0.420       0.724
C(iso3)[T.IRL]                          0.4510      0.097      4.656      0.000       0.253       0.649
C(iso3)[T.ISR]                          0.7330      0.058     12.537      0.000       0.614       0.852
C(iso3)[T.ITA]                          0.0121      0.050      0.242      0.811      -0.090       0.114
C(iso3)[T.JPN]                          0.3281      0.024     13.845      0.000       0.280       0.377
C(iso3)[T.KOR]                         -0.1851      0.015    -12.087      0.000      -0.216      -0.154
C(iso3)[T.MEX]                         -0.0399      0.041     -0.984      0.333      -0.123       0.043
C(iso3)[T.MYS]                          0.0841      0.024      3.562      0.001       0.036       0.132
C(iso3)[T.NLD]                          0.3418      0.035      9.787      0.000       0.271       0.413
C(iso3)[T.NOR]                         -0.0480      0.032     -1.488      0.147      -0.114       0.018
C(iso3)[T.SAU]                          0.2926      0.027     10.747      0.000       0.237       0.348
C(iso3)[T.SGP]                          0.2620      0.022     11.652      0.000       0.216       0.308
C(iso3)[T.SWE]                          0.4950      0.027     18.039      0.000       0.439       0.551
C(iso3)[T.THA]                         -0.0666      0.038     -1.733      0.093      -0.145       0.012
C(iso3)[T.TUR]                         -0.2710      0.031     -8.627      0.000      -0.335      -0.207
C(iso3)[T.USA]                          0.5970      0.045     13.190      0.000       0.505       0.689
C(iso3)[T.ZAF]                         -0.1882      0.037     -5.142      0.000      -0.263      -0.113
size                                   -0.1956      0.025     -7.919      0.000      -0.246      -0.145
leverage                                0.3535      0.205      1.722      0.095      -0.066       0.773
roa                                    -2.6034      0.502     -5.181      0.000      -3.630      -1.577
growth                                  0.4128      0.066      6.248      0.000       0.278       0.548
end_2026_05                            -0.0194      0.262     -0.074      0.942      -0.555       0.517
end_2026_07                             0.0913      0.049      1.873      0.071      -0.008       0.191
end_2026_08                            -0.1543      0.031     -4.936      0.000      -0.218      -0.090
rebuilt                                 0.1513      0.052      2.926      0.006       0.046       0.257
ln_analysts                             0.2873      0.084      3.411      0.002       0.115       0.459
ln_dispersion                           0.0121      0.047      0.259      0.798      -0.083       0.107
==============================================================================
Omnibus:                      467.854   Durbin-Watson:                   1.889
Prob(Omnibus):                  0.000   Jarque-Bera (JB):             1083.825
Skew:                           0.735   Prob(JB):                    4.47e-236
Kurtosis:                       5.190   Cond. No.                         724.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 15. EV/EBITDA - M3 residual corruption

Relates to Section 3.2, what is left of corruption after income.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.252
Model:                            OLS   Adj. R-squared:                  0.249
Method:                 Least Squares   F-statistic:                     112.8
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.32e-23
Time:                        10:44:09   Log-Likelihood:                -5896.4
No. Observations:                5030   AIC:                         1.184e+04
Df Residuals:                    5008   BIC:                         1.198e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.9484      1.427      2.066      0.048       0.034       5.863
C(sector)[T.Communication Services]    -0.0355      0.091     -0.389      0.700      -0.222       0.151
C(sector)[T.Consumer Cyclical]         -0.0802      0.074     -1.078      0.289      -0.232       0.072
C(sector)[T.Consumer Defensive]         0.0480      0.048      0.996      0.327      -0.050       0.146
C(sector)[T.Energy]                    -0.3543      0.067     -5.279      0.000      -0.491      -0.217
C(sector)[T.Healthcare]                 0.3392      0.070      4.849      0.000       0.196       0.482
C(sector)[T.Industrials]                0.1764      0.039      4.508      0.000       0.097       0.256
C(sector)[T.Real Estate]                0.2498      0.083      2.997      0.005       0.080       0.420
C(sector)[T.Technology]                 0.6909      0.119      5.805      0.000       0.448       0.934
C(sector)[T.Utilities]                  0.0763      0.074      1.027      0.313      -0.075       0.228
size                                   -0.1424      0.064     -2.235      0.033      -0.272      -0.012
leverage                                0.3856      0.171      2.258      0.031       0.037       0.734
roa                                    -2.9332      0.928     -3.161      0.004      -4.828      -1.038
growth                                  0.3707      0.053      6.937      0.000       0.262       0.480
end_2026_05                             0.0247      0.203      0.122      0.904      -0.389       0.439
end_2026_07                             0.2265      0.073      3.094      0.004       0.077       0.376
end_2026_08                            -0.0069      0.062     -0.111      0.912      -0.134       0.120
rebuilt                                 0.3169      0.140      2.257      0.031       0.030       0.604
corruption_residual                    -0.1386      0.133     -1.040      0.307      -0.411       0.134
growth_avg5                             0.1482      0.033      4.530      0.000       0.081       0.215
inflation_avg5                         -0.0164      0.003     -5.551      0.000      -0.022      -0.010
ln_gdppc_avg5                           0.1980      0.056      3.540      0.001       0.084       0.312
==============================================================================
Omnibus:                      348.615   Durbin-Watson:                   1.871
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              584.108
Skew:                           0.531   Prob(JB):                    1.45e-127
Kurtosis:                       4.288   Cond. No.                         618.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 16. P/E - M1

Relates to Appendix 3 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.221
Model:                            OLS   Adj. R-squared:                  0.218
Method:                 Least Squares   F-statistic:                     99.71
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.04e-21
Time:                        10:44:10   Log-Likelihood:                -5568.1
No. Observations:                4555   AIC:                         1.117e+04
Df Residuals:                    4537   BIC:                         1.129e+04
Df Model:                          17                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               6.1952      1.634      3.792      0.001       2.858       9.532
C(sector)[T.Communication Services]     0.0841      0.072      1.173      0.250      -0.062       0.231
C(sector)[T.Consumer Cyclical]         -0.0481      0.068     -0.703      0.488      -0.188       0.092
C(sector)[T.Consumer Defensive]         0.0218      0.051      0.424      0.675      -0.083       0.127
C(sector)[T.Energy]                    -0.1863      0.077     -2.434      0.021      -0.343      -0.030
C(sector)[T.Healthcare]                 0.2912      0.081      3.599      0.001       0.126       0.456
C(sector)[T.Industrials]                0.0988      0.079      1.246      0.222      -0.063       0.261
C(sector)[T.Real Estate]               -0.2974      0.078     -3.829      0.001      -0.456      -0.139
C(sector)[T.Technology]                 0.6439      0.077      8.331      0.000       0.486       0.802
C(sector)[T.Utilities]                 -0.0856      0.050     -1.720      0.096      -0.187       0.016
size                                   -0.1277      0.066     -1.931      0.063      -0.263       0.007
leverage                               -0.0977      0.113     -0.862      0.396      -0.329       0.134
roa                                    -5.9946      1.291     -4.644      0.000      -8.631      -3.358
growth                                  0.3972      0.048      8.249      0.000       0.299       0.496
end_2026_05                             0.1218      0.240      0.508      0.615      -0.368       0.611
end_2026_07                             0.1893      0.082      2.300      0.029       0.021       0.357
end_2026_08                            -0.2040      0.101     -2.024      0.052      -0.410       0.002
rebuilt                                 0.4280      0.088      4.882      0.000       0.249       0.607
==============================================================================
Omnibus:                      450.340   Durbin-Watson:                   1.884
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              675.873
Skew:                           0.747   Prob(JB):                    1.72e-147
Kurtosis:                       4.153   Cond. No.                         476.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 17. P/E - M2

Relates to Appendix 3 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.267
Model:                            OLS   Adj. R-squared:                  0.264
Method:                 Least Squares   F-statistic:                     259.9
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.01e-28
Time:                        10:44:10   Log-Likelihood:                -5428.3
No. Observations:                4555   AIC:                         1.090e+04
Df Residuals:                    4534   BIC:                         1.103e+04
Df Model:                          20                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               5.5570      1.452      3.828      0.001       2.592       8.522
C(sector)[T.Communication Services]     0.1140      0.066      1.723      0.095      -0.021       0.249
C(sector)[T.Consumer Cyclical]         -0.0089      0.071     -0.125      0.901      -0.154       0.136
C(sector)[T.Consumer Defensive]         0.0639      0.055      1.171      0.251      -0.048       0.175
C(sector)[T.Energy]                    -0.1800      0.076     -2.359      0.025      -0.336      -0.024
C(sector)[T.Healthcare]                 0.2756      0.077      3.587      0.001       0.119       0.432
C(sector)[T.Industrials]                0.1206      0.073      1.653      0.109      -0.028       0.270
C(sector)[T.Real Estate]               -0.2590      0.077     -3.385      0.002      -0.415      -0.103
C(sector)[T.Technology]                 0.6297      0.083      7.629      0.000       0.461       0.798
C(sector)[T.Utilities]                 -0.0583      0.054     -1.083      0.287      -0.168       0.052
size                                   -0.1384      0.062     -2.250      0.032      -0.264      -0.013
leverage                               -0.0316      0.085     -0.371      0.713      -0.206       0.142
roa                                    -5.8923      1.094     -5.388      0.000      -8.126      -3.659
growth                                  0.3904      0.050      7.845      0.000       0.289       0.492
end_2026_05                             0.0846      0.222      0.382      0.705      -0.368       0.537
end_2026_07                             0.2019      0.080      2.518      0.017       0.038       0.366
end_2026_08                            -0.0455      0.081     -0.560      0.579      -0.211       0.120
rebuilt                                 0.4728      0.129      3.664      0.001       0.209       0.736
corruption_avg5                         0.2268      0.075      3.042      0.005       0.075       0.379
growth_avg5                             0.1826      0.038      4.832      0.000       0.105       0.260
inflation_avg5                         -0.0056      0.004     -1.363      0.183      -0.014       0.003
==============================================================================
Omnibus:                      489.587   Durbin-Watson:                   1.846
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              756.451
Skew:                           0.785   Prob(JB):                    5.48e-165
Kurtosis:                       4.232   Cond. No.                         489.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 18. P/E - M3

Relates to Appendix 3 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.283
Model:                            OLS   Adj. R-squared:                  0.280
Method:                 Least Squares   F-statistic:                     218.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.12e-27
Time:                        10:44:10   Log-Likelihood:                -5379.2
No. Observations:                4555   AIC:                         1.080e+04
Df Residuals:                    4533   BIC:                         1.094e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.0167      1.539      1.960      0.059      -0.126       6.160
C(sector)[T.Communication Services]     0.0936      0.063      1.480      0.149      -0.036       0.223
C(sector)[T.Consumer Cyclical]         -0.0290      0.068     -0.425      0.674      -0.168       0.110
C(sector)[T.Consumer Defensive]         0.0522      0.052      1.008      0.321      -0.053       0.158
C(sector)[T.Energy]                    -0.1975      0.080     -2.479      0.019      -0.360      -0.035
C(sector)[T.Healthcare]                 0.2360      0.058      4.089      0.000       0.118       0.354
C(sector)[T.Industrials]                0.1037      0.065      1.600      0.120      -0.029       0.236
C(sector)[T.Real Estate]               -0.2433      0.086     -2.820      0.008      -0.419      -0.067
C(sector)[T.Technology]                 0.5788      0.091      6.362      0.000       0.393       0.765
C(sector)[T.Utilities]                 -0.0712      0.053     -1.334      0.192      -0.180       0.038
size                                   -0.1550      0.056     -2.766      0.010      -0.269      -0.041
leverage                               -0.1707      0.101     -1.687      0.102      -0.377       0.036
roa                                    -6.1377      1.010     -6.075      0.000      -8.201      -4.074
growth                                  0.3930      0.052      7.498      0.000       0.286       0.500
end_2026_05                            -0.0070      0.247     -0.028      0.977      -0.511       0.497
end_2026_07                             0.1152      0.067      1.722      0.095      -0.021       0.252
end_2026_08                            -0.0282      0.096     -0.295      0.770      -0.223       0.167
rebuilt                                 0.3311      0.135      2.459      0.020       0.056       0.606
corruption_avg5                        -0.0996      0.135     -0.736      0.468      -0.376       0.177
growth_avg5                             0.1696      0.037      4.639      0.000       0.095       0.244
inflation_avg5                         -0.0114      0.003     -4.333      0.000      -0.017      -0.006
ln_gdppc_avg5                           0.3205      0.111      2.900      0.007       0.095       0.546
==============================================================================
Omnibus:                      493.055   Durbin-Watson:                   1.875
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              766.678
Skew:                           0.787   Prob(JB):                    3.30e-167
Kurtosis:                       4.250   Cond. No.                         699.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 19. P/E - M4

Relates to Appendix 3 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.287
Model:                            OLS   Adj. R-squared:                  0.283
Method:                 Least Squares   F-statistic:                     122.4
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.26e-23
Time:                        10:44:10   Log-Likelihood:                -5367.7
No. Observations:                4555   AIC:                         1.078e+04
Df Residuals:                    4532   BIC:                         1.093e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.7005      1.609      2.300      0.029       0.414       6.987
C(sector)[T.Communication Services]     0.0880      0.064      1.383      0.177      -0.042       0.218
C(sector)[T.Consumer Cyclical]         -0.0329      0.068     -0.482      0.633      -0.172       0.106
C(sector)[T.Consumer Defensive]         0.0482      0.051      0.940      0.355      -0.056       0.153
C(sector)[T.Energy]                    -0.1946      0.078     -2.501      0.018      -0.354      -0.036
C(sector)[T.Healthcare]                 0.2261      0.057      3.968      0.000       0.110       0.343
C(sector)[T.Industrials]                0.1003      0.065      1.546      0.133      -0.032       0.233
C(sector)[T.Real Estate]               -0.2605      0.091     -2.860      0.008      -0.447      -0.075
C(sector)[T.Technology]                 0.5727      0.093      6.191      0.000       0.384       0.762
C(sector)[T.Utilities]                 -0.0699      0.053     -1.324      0.195      -0.178       0.038
size                                   -0.1565      0.056     -2.806      0.009      -0.270      -0.043
leverage                               -0.2001      0.100     -2.010      0.054      -0.403       0.003
roa                                    -6.2026      1.007     -6.158      0.000      -8.260      -4.145
growth                                  0.3939      0.052      7.586      0.000       0.288       0.500
end_2026_05                             0.0047      0.257      0.018      0.986      -0.520       0.530
end_2026_07                             0.1246      0.067      1.872      0.071      -0.011       0.261
end_2026_08                            -0.0221      0.093     -0.239      0.813      -0.211       0.167
rebuilt                                 0.3357      0.136      2.467      0.020       0.058       0.613
corruption_avg5                        -0.0924      0.133     -0.697      0.491      -0.364       0.179
growth_avg5                             0.1953      0.040      4.892      0.000       0.114       0.277
inflation_avg5                         -0.0128      0.003     -4.779      0.000      -0.018      -0.007
ln_gdppc_avg5                           0.2872      0.110      2.616      0.014       0.063       0.511
disclosure_last                        -0.0467      0.022     -2.165      0.039      -0.091      -0.003
==============================================================================
Omnibus:                      488.436   Durbin-Watson:                   1.872
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              750.578
Skew:                           0.786   Prob(JB):                    1.03e-163
Kurtosis:                       4.217   Cond. No.                         804.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 20. P/E - M5

Relates to Appendix 3 and Table 8.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.347
Model:                            OLS   Adj. R-squared:                  0.338
Method:                 Least Squares   F-statistic:                     291.2
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           7.33e-29
Time:                        10:44:10   Log-Likelihood:                -3603.9
No. Observations:                3434   AIC:                             7308.
Df Residuals:                    3384   BIC:                             7615.
Df Model:                          49                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               7.7708      0.450     17.278      0.000       6.852       8.689
C(sector)[T.Communication Services]     0.0058      0.075      0.077      0.939      -0.148       0.159
C(sector)[T.Consumer Cyclical]         -0.1538      0.070     -2.205      0.035      -0.296      -0.011
C(sector)[T.Consumer Defensive]         0.0069      0.054      0.127      0.900      -0.104       0.117
C(sector)[T.Energy]                    -0.3011      0.075     -4.008      0.000      -0.455      -0.148
C(sector)[T.Healthcare]                 0.1159      0.054      2.146      0.040       0.006       0.226
C(sector)[T.Industrials]                0.0685      0.070      0.974      0.338      -0.075       0.212
C(sector)[T.Real Estate]               -0.2658      0.122     -2.173      0.038      -0.516      -0.016
C(sector)[T.Technology]                 0.4459      0.105      4.236      0.000       0.231       0.661
C(sector)[T.Utilities]                 -0.0611      0.089     -0.690      0.495      -0.242       0.120
C(iso3)[T.BRA]                         -0.4097      0.032    -12.858      0.000      -0.475      -0.345
C(iso3)[T.CAN]                          0.2401      0.030      7.874      0.000       0.178       0.302
C(iso3)[T.CHE]                          0.5411      0.026     20.961      0.000       0.488       0.594
C(iso3)[T.CHN]                          0.2899      0.048      6.040      0.000       0.192       0.388
C(iso3)[T.DEU]                         -0.0743      0.017     -4.339      0.000      -0.109      -0.039
C(iso3)[T.DNK]                         -0.0890      0.035     -2.578      0.015      -0.160      -0.018
C(iso3)[T.ESP]                         -0.1983      0.048     -4.100      0.000      -0.297      -0.100
C(iso3)[T.FIN]                          0.2443      0.017     14.556      0.000       0.210       0.279
C(iso3)[T.FRA]                          0.0297      0.041      0.723      0.475      -0.054       0.113
C(iso3)[T.GBR]                          0.0872      0.044      1.965      0.059      -0.003       0.178
C(iso3)[T.GRC]                         -0.0135      0.050     -0.273      0.787      -0.115       0.088
C(iso3)[T.HKG]                         -0.2950      0.025    -11.606      0.000      -0.347      -0.243
C(iso3)[T.IDN]                         -0.6327      0.013    -48.157      0.000      -0.660      -0.606
C(iso3)[T.IND]                          0.4055      0.059      6.919      0.000       0.286       0.525
C(iso3)[T.IRL]                          0.3587      0.074      4.823      0.000       0.207       0.511
C(iso3)[T.ISR]                          0.5041      0.067      7.541      0.000       0.368       0.641
C(iso3)[T.ITA]                         -0.0468      0.034     -1.364      0.183      -0.117       0.023
C(iso3)[T.JPN]                         -0.0741      0.029     -2.556      0.016      -0.133      -0.015
C(iso3)[T.KOR]                         -0.4317      0.010    -44.567      0.000      -0.451      -0.412
C(iso3)[T.MEX]                         -0.1310      0.037     -3.506      0.001      -0.207      -0.055
C(iso3)[T.MYS]                         -0.1326      0.021     -6.364      0.000      -0.175      -0.090
C(iso3)[T.NLD]                          0.1567      0.022      7.088      0.000       0.112       0.202
C(iso3)[T.NOR]                         -0.1400      0.019     -7.471      0.000      -0.178      -0.102
C(iso3)[T.SAU]                          0.1046      0.021      5.029      0.000       0.062       0.147
C(iso3)[T.SGP]                         -0.0019      0.016     -0.118      0.907      -0.035       0.032
C(iso3)[T.SWE]                          0.3011      0.014     22.224      0.000       0.273       0.329
C(iso3)[T.THA]                         -0.3480      0.029    -11.834      0.000      -0.408      -0.288
C(iso3)[T.TUR]                         -0.3287      0.029    -11.274      0.000      -0.388      -0.269
C(iso3)[T.USA]                          0.3510      0.034     10.187      0.000       0.281       0.421
C(iso3)[T.ZAF]                         -0.2620      0.018    -14.552      0.000      -0.299      -0.225
size                                   -0.2276      0.012    -19.411      0.000      -0.252      -0.204
leverage                               -0.2443      0.087     -2.814      0.009      -0.422      -0.067
roa                                    -6.2978      0.395    -15.964      0.000      -7.104      -5.492
growth                                  0.4659      0.056      8.358      0.000       0.352       0.580
end_2026_05                            -0.0143      0.308     -0.046      0.963      -0.642       0.614
end_2026_07                            -0.0130      0.035     -0.368      0.715      -0.085       0.059
end_2026_08                            -0.1373      0.083     -1.648      0.110      -0.307       0.033
rebuilt                                 0.1984      0.042      4.750      0.000       0.113       0.284
ln_analysts                             0.3266      0.096      3.389      0.002       0.130       0.523
ln_dispersion                          -0.0077      0.047     -0.164      0.870      -0.104       0.088
==============================================================================
Omnibus:                      566.249   Durbin-Watson:                   1.933
Prob(Omnibus):                  0.000   Jarque-Bera (JB):             1214.427
Skew:                           0.966   Prob(JB):                    1.95e-264
Kurtosis:                       5.180   Cond. No.                         709.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 21. P/E - M3 residual corruption

Relates to Section 3.2, what is left of corruption after income.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.283
Model:                            OLS   Adj. R-squared:                  0.280
Method:                 Least Squares   F-statistic:                     218.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.12e-27
Time:                        10:44:11   Log-Likelihood:                -5379.2
No. Observations:                4555   AIC:                         1.080e+04
Df Residuals:                    4533   BIC:                         1.094e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.7995      1.390      2.733      0.010       0.961       6.638
C(sector)[T.Communication Services]     0.0936      0.063      1.480      0.149      -0.036       0.223
C(sector)[T.Consumer Cyclical]         -0.0290      0.068     -0.425      0.674      -0.168       0.110
C(sector)[T.Consumer Defensive]         0.0522      0.052      1.008      0.321      -0.053       0.158
C(sector)[T.Energy]                    -0.1975      0.080     -2.479      0.019      -0.360      -0.035
C(sector)[T.Healthcare]                 0.2360      0.058      4.089      0.000       0.118       0.354
C(sector)[T.Industrials]                0.1037      0.065      1.600      0.120      -0.029       0.236
C(sector)[T.Real Estate]               -0.2433      0.086     -2.820      0.008      -0.419      -0.067
C(sector)[T.Technology]                 0.5788      0.091      6.362      0.000       0.393       0.765
C(sector)[T.Utilities]                 -0.0712      0.053     -1.334      0.192      -0.180       0.038
size                                   -0.1550      0.056     -2.766      0.010      -0.269      -0.041
leverage                               -0.1707      0.101     -1.687      0.102      -0.377       0.036
roa                                    -6.1377      1.010     -6.075      0.000      -8.201      -4.074
growth                                  0.3930      0.052      7.498      0.000       0.286       0.500
end_2026_05                            -0.0070      0.247     -0.028      0.977      -0.511       0.497
end_2026_07                             0.1152      0.067      1.722      0.095      -0.021       0.252
end_2026_08                            -0.0282      0.096     -0.295      0.770      -0.223       0.167
rebuilt                                 0.3311      0.135      2.459      0.020       0.056       0.606
corruption_residual                    -0.0996      0.135     -0.736      0.468      -0.376       0.177
growth_avg5                             0.1696      0.037      4.639      0.000       0.095       0.244
inflation_avg5                         -0.0114      0.003     -4.333      0.000      -0.017      -0.006
ln_gdppc_avg5                           0.2358      0.059      3.968      0.000       0.114       0.357
==============================================================================
Omnibus:                      493.055   Durbin-Watson:                   1.875
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              766.678
Skew:                           0.787   Prob(JB):                    3.30e-167
Kurtosis:                       4.250   Cond. No.                         616.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 22. MULTILEVEL EV/Sales - M3

Relates to Appendix 4.

```
                     Mixed Linear Model Regression Results
===============================================================================
Model:                     MixedLM        Dependent Variable:        ln_dv     
No. Observations:          5413           Method:                    REML      
No. Groups:                31             Scale:                     0.9520    
Min. group size:           21             Log-Likelihood:            -7605.9705
Max. group size:           1765           Converged:                 Yes       
Mean group size:           174.6                                               
-------------------------------------------------------------------------------
                                    Coef.  Std.Err.    z    P>|z| [0.025 0.975]
-------------------------------------------------------------------------------
Intercept                            2.375    1.026   2.314 0.021  0.363  4.386
C(sector)[T.Communication Services]  0.323    0.071   4.548 0.000  0.184  0.463
C(sector)[T.Consumer Cyclical]      -0.281    0.055  -5.140 0.000 -0.388 -0.174
C(sector)[T.Consumer Defensive]     -0.224    0.063  -3.541 0.000 -0.348 -0.100
C(sector)[T.Energy]                 -0.026    0.077  -0.341 0.733 -0.177  0.125
C(sector)[T.Healthcare]              0.569    0.057  10.025 0.000  0.458  0.681
C(sector)[T.Industrials]             0.119    0.049   2.443 0.015  0.024  0.215
C(sector)[T.Real Estate]             0.926    0.082  11.239 0.000  0.764  1.087
C(sector)[T.Technology]              0.666    0.053  12.667 0.000  0.563  0.769
C(sector)[T.Utilities]               0.822    0.077  10.633 0.000  0.670  0.973
size                                -0.187    0.010 -18.218 0.000 -0.207 -0.167
leverage                             0.761    0.085   8.923 0.000  0.594  0.928
roa                                  1.108    0.184   6.011 0.000  0.747  1.469
growth                               0.606    0.038  16.089 0.000  0.532  0.680
corruption_avg5                      0.018    0.115   0.156 0.876 -0.207  0.243
growth_avg5                          0.109    0.032   3.360 0.001  0.045  0.172
inflation_avg5                      -0.007    0.006  -1.229 0.219 -0.019  0.004
ln_gdppc_avg5                        0.149    0.106   1.400 0.161 -0.060  0.358
end_2026_05                         -0.193    0.272  -0.710 0.478 -0.726  0.340
end_2026_07                          0.027    0.084   0.320 0.749 -0.138  0.192
end_2026_08                         -0.333    0.094  -3.529 0.000 -0.517 -0.148
rebuilt                              0.194    0.096   2.030 0.042  0.007  0.382
Group Var                            0.049    0.018                            
===============================================================================
```

## Extract 23. MULTILEVEL EV/Sales - M4

Relates to Appendix 4.

```
                     Mixed Linear Model Regression Results
===============================================================================
Model:                     MixedLM        Dependent Variable:        ln_dv     
No. Observations:          5413           Method:                    REML      
No. Groups:                31             Scale:                     0.9519    
Min. group size:           21             Log-Likelihood:            -7607.2983
Max. group size:           1765           Converged:                 Yes       
Mean group size:           174.6                                               
-------------------------------------------------------------------------------
                                    Coef.  Std.Err.    z    P>|z| [0.025 0.975]
-------------------------------------------------------------------------------
Intercept                            2.844    1.041   2.731 0.006  0.803  4.885
C(sector)[T.Communication Services]  0.322    0.071   4.535 0.000  0.183  0.462
C(sector)[T.Consumer Cyclical]      -0.282    0.055  -5.159 0.000 -0.389 -0.175
C(sector)[T.Consumer Defensive]     -0.224    0.063  -3.553 0.000 -0.348 -0.101
C(sector)[T.Energy]                 -0.025    0.077  -0.325 0.745 -0.176  0.126
C(sector)[T.Healthcare]              0.567    0.057   9.982 0.000  0.456  0.679
C(sector)[T.Industrials]             0.119    0.049   2.430 0.015  0.023  0.214
C(sector)[T.Real Estate]             0.925    0.082  11.228 0.000  0.763  1.086
C(sector)[T.Technology]              0.664    0.053  12.638 0.000  0.561  0.767
C(sector)[T.Utilities]               0.822    0.077  10.638 0.000  0.670  0.973
size                                -0.187    0.010 -18.258 0.000 -0.207 -0.167
leverage                             0.758    0.085   8.889 0.000  0.591  0.925
roa                                  1.104    0.184   5.988 0.000  0.742  1.465
growth                               0.606    0.038  16.088 0.000  0.532  0.680
corruption_avg5                      0.014    0.112   0.128 0.899 -0.205  0.234
growth_avg5                          0.127    0.033   3.823 0.000  0.062  0.192
inflation_avg5                      -0.008    0.006  -1.364 0.173 -0.019  0.003
ln_gdppc_avg5                        0.130    0.105   1.245 0.213 -0.075  0.335
disclosure_last                     -0.041    0.024  -1.742 0.082 -0.087  0.005
end_2026_05                         -0.191    0.272  -0.702 0.483 -0.724  0.342
end_2026_07                          0.029    0.084   0.350 0.727 -0.135  0.194
end_2026_08                         -0.331    0.094  -3.513 0.000 -0.516 -0.146
rebuilt                              0.196    0.096   2.047 0.041  0.008  0.383
Group Var                            0.045    0.017                            
===============================================================================
```

## Extract 24. ROBUST without China | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.271
Model:                            OLS   Adj. R-squared:                  0.267
Method:                 Least Squares   F-statistic:                     853.0
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.38e-35
Time:                        10:46:18   Log-Likelihood:                -4968.7
No. Observations:                3648   AIC:                             9981.
Df Residuals:                    3626   BIC:                         1.012e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -2.0753      1.094     -1.896      0.068      -4.314       0.163
C(sector)[T.Communication Services]     0.2362      0.129      1.831      0.077      -0.028       0.500
C(sector)[T.Consumer Cyclical]         -0.3815      0.124     -3.080      0.004      -0.635      -0.128
C(sector)[T.Consumer Defensive]        -0.4116      0.108     -3.797      0.001      -0.633      -0.190
C(sector)[T.Energy]                    -0.0945      0.088     -1.069      0.294      -0.275       0.086
C(sector)[T.Healthcare]                 0.4922      0.126      3.896      0.001       0.234       0.751
C(sector)[T.Industrials]                0.0046      0.110      0.042      0.967      -0.220       0.230
C(sector)[T.Real Estate]                0.8951      0.171      5.220      0.000       0.544       1.246
C(sector)[T.Technology]                 0.4841      0.117      4.122      0.000       0.244       0.724
C(sector)[T.Utilities]                  0.6984      0.127      5.502      0.000       0.439       0.958
size                                   -0.0756      0.029     -2.585      0.015      -0.135      -0.016
leverage                                0.8098      0.167      4.856      0.000       0.469       1.151
roa                                     1.3921      0.569      2.448      0.021       0.229       2.555
growth                                  0.6755      0.082      8.286      0.000       0.509       0.842
corruption_avg5                        -0.1105      0.110     -1.008      0.322      -0.335       0.114
growth_avg5                             0.1649      0.043      3.804      0.001       0.076       0.254
inflation_avg5                         -0.0067      0.003     -2.079      0.047      -0.013      -0.000
ln_gdppc_avg5                           0.3370      0.079      4.274      0.000       0.176       0.498
end_2026_05                             0.0254      0.273      0.093      0.927      -0.534       0.585
end_2026_07                             0.1222      0.103      1.185      0.246      -0.089       0.333
end_2026_08                            -0.3279      0.053     -6.237      0.000      -0.435      -0.220
rebuilt                                 0.1877      0.122      1.539      0.135      -0.062       0.437
==============================================================================
Omnibus:                      105.885   Durbin-Watson:                   1.850
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              202.284
Skew:                           0.209   Prob(JB):                     1.19e-44
Kurtosis:                       4.075   Cond. No.                         633.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 25. ROBUST without China | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.273
Model:                            OLS   Adj. R-squared:                  0.269
Method:                 Least Squares   F-statistic:                     896.5
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           2.08e-35
Time:                        10:46:19   Log-Likelihood:                -4964.5
No. Observations:                3648   AIC:                             9975.
Df Residuals:                    3625   BIC:                         1.012e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -1.6387      1.145     -1.431      0.163      -3.980       0.703
C(sector)[T.Communication Services]     0.2341      0.130      1.805      0.081      -0.031       0.499
C(sector)[T.Consumer Cyclical]         -0.3842      0.124     -3.092      0.004      -0.638      -0.130
C(sector)[T.Consumer Defensive]        -0.4137      0.109     -3.797      0.001      -0.637      -0.191
C(sector)[T.Energy]                    -0.0909      0.087     -1.039      0.307      -0.270       0.088
C(sector)[T.Healthcare]                 0.4831      0.126      3.840      0.001       0.226       0.740
C(sector)[T.Industrials]                0.0023      0.111      0.021      0.983      -0.224       0.229
C(sector)[T.Real Estate]                0.8908      0.171      5.204      0.000       0.541       1.241
C(sector)[T.Technology]                 0.4780      0.119      4.020      0.000       0.235       0.721
C(sector)[T.Utilities]                  0.6995      0.128      5.475      0.000       0.438       0.961
size                                   -0.0770      0.030     -2.573      0.015      -0.138      -0.016
leverage                                0.7913      0.160      4.933      0.000       0.463       1.119
roa                                     1.3700      0.565      2.426      0.022       0.215       2.525
growth                                  0.6753      0.082      8.275      0.000       0.508       0.842
corruption_avg5                        -0.1060      0.109     -0.972      0.339      -0.329       0.117
growth_avg5                             0.1789      0.044      4.046      0.000       0.088       0.269
inflation_avg5                         -0.0071      0.003     -2.251      0.032      -0.014      -0.001
ln_gdppc_avg5                           0.3181      0.077      4.133      0.000       0.161       0.476
disclosure_last                        -0.0316      0.015     -2.095      0.045      -0.062      -0.001
end_2026_05                             0.0326      0.281      0.116      0.908      -0.541       0.606
end_2026_07                             0.1293      0.102      1.266      0.216      -0.080       0.338
end_2026_08                            -0.3250      0.053     -6.133      0.000      -0.433      -0.217
rebuilt                                 0.1913      0.123      1.555      0.131      -0.060       0.443
==============================================================================
Omnibus:                      111.624   Durbin-Watson:                   1.849
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              212.848
Skew:                           0.224   Prob(JB):                     6.03e-47
Kurtosis:                       4.095   Cond. No.                         708.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 26. ROBUST without China | EV/Sales | H2b (M5)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.346
Model:                            OLS   Adj. R-squared:                  0.336
Method:                 Least Squares   F-statistic:                     273.3
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.23e-27
Time:                        10:46:19   Log-Likelihood:                -3857.1
No. Observations:                3069   AIC:                             7812.
Df Residuals:                    3020   BIC:                             8108.
Df Model:                          48                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.6298      0.478      7.601      0.000       2.653       4.607
C(sector)[T.Communication Services]     0.1012      0.126      0.805      0.427      -0.156       0.358
C(sector)[T.Consumer Cyclical]         -0.5162      0.102     -5.044      0.000      -0.726      -0.307
C(sector)[T.Consumer Defensive]        -0.5021      0.101     -4.952      0.000      -0.709      -0.295
C(sector)[T.Energy]                    -0.2191      0.085     -2.584      0.015      -0.392      -0.046
C(sector)[T.Healthcare]                 0.2731      0.103      2.649      0.013       0.062       0.484
C(sector)[T.Industrials]               -0.0368      0.111     -0.332      0.742      -0.264       0.190
C(sector)[T.Real Estate]                0.7757      0.160      4.842      0.000       0.448       1.103
C(sector)[T.Technology]                 0.3637      0.098      3.700      0.001       0.163       0.565
C(sector)[T.Utilities]                  0.7007      0.123      5.710      0.000       0.450       0.952
C(iso3)[T.BRA]                         -0.2875      0.038     -7.655      0.000      -0.364      -0.211
C(iso3)[T.CAN]                          0.2737      0.040      6.794      0.000       0.191       0.356
C(iso3)[T.CHE]                          0.4531      0.046      9.790      0.000       0.358       0.548
C(iso3)[T.DEU]                         -0.3068      0.037     -8.300      0.000      -0.382      -0.231
C(iso3)[T.DNK]                          0.1050      0.039      2.667      0.012       0.024       0.186
C(iso3)[T.ESP]                         -0.2972      0.036     -8.285      0.000      -0.371      -0.224
C(iso3)[T.FIN]                         -0.0988      0.026     -3.807      0.001      -0.152      -0.046
C(iso3)[T.FRA]                         -0.1241      0.050     -2.479      0.019      -0.226      -0.022
C(iso3)[T.GBR]                          0.0140      0.031      0.446      0.659      -0.050       0.078
C(iso3)[T.GRC]                         -0.0383      0.050     -0.758      0.455      -0.142       0.065
C(iso3)[T.HKG]                          0.0187      0.065      0.289      0.775      -0.114       0.151
C(iso3)[T.IDN]                         -0.4819      0.039    -12.368      0.000      -0.562      -0.402
C(iso3)[T.IND]                          0.4371      0.044      9.824      0.000       0.346       0.528
C(iso3)[T.IRL]                          0.1837      0.047      3.876      0.001       0.087       0.281
C(iso3)[T.ISR]                          0.6900      0.042     16.289      0.000       0.603       0.777
C(iso3)[T.ITA]                         -0.1217      0.042     -2.912      0.007      -0.207      -0.036
C(iso3)[T.JPN]                         -0.0671      0.034     -1.987      0.056      -0.136       0.002
C(iso3)[T.KOR]                         -0.4957      0.023    -21.962      0.000      -0.542      -0.450
C(iso3)[T.MEX]                          0.1576      0.055      2.879      0.007       0.046       0.270
C(iso3)[T.MYS]                         -0.0856      0.015     -5.637      0.000      -0.117      -0.055
C(iso3)[T.NLD]                          0.1917      0.046      4.201      0.000       0.098       0.285
C(iso3)[T.NOR]                          0.2101      0.041      5.184      0.000       0.127       0.293
C(iso3)[T.SAU]                          0.2884      0.051      5.650      0.000       0.184       0.393
C(iso3)[T.SGP]                          0.1142      0.033      3.452      0.002       0.047       0.182
C(iso3)[T.SWE]                          0.2647      0.038      6.940      0.000       0.187       0.343
C(iso3)[T.THA]                         -0.3374      0.026    -13.056      0.000      -0.390      -0.285
C(iso3)[T.TUR]                         -0.2886      0.030     -9.610      0.000      -0.350      -0.227
C(iso3)[T.USA]                          0.2838      0.033      8.562      0.000       0.216       0.352
C(iso3)[T.ZAF]                         -0.3311      0.060     -5.477      0.000      -0.455      -0.207
size                                   -0.1957      0.026     -7.612      0.000      -0.248      -0.143
leverage                                0.6437      0.144      4.467      0.000       0.349       0.938
roa                                     1.1124      0.402      2.770      0.010       0.291       1.934
growth                                  0.6617      0.075      8.837      0.000       0.509       0.815
ln_analysts                             0.4692      0.058      8.040      0.000       0.350       0.589
ln_dispersion                          -0.0528      0.038     -1.394      0.174      -0.130       0.025
end_2026_05                             0.0850      0.272      0.312      0.757      -0.472       0.642
end_2026_07                            -0.0454      0.072     -0.630      0.533      -0.193       0.102
end_2026_08                            -0.2521      0.038     -6.560      0.000      -0.331      -0.173
rebuilt                                 0.0898      0.042      2.126      0.042       0.003       0.176
==============================================================================
Omnibus:                      148.832   Durbin-Watson:                   1.904
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              359.548
Skew:                           0.278   Prob(JB):                     8.42e-79
Kurtosis:                       4.582   Cond. No.                         617.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 27. ROBUST without the United States | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.273
Model:                            OLS   Adj. R-squared:                  0.270
Method:                 Least Squares   F-statistic:                     709.7
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           7.68e-34
Time:                        10:46:19   Log-Likelihood:                -6214.4
No. Observations:                4373   AIC:                         1.247e+04
Df Residuals:                    4351   BIC:                         1.261e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.7719      2.302      1.204      0.238      -1.936       7.480
C(sector)[T.Communication Services]     0.2354      0.103      2.275      0.030       0.024       0.447
C(sector)[T.Consumer Cyclical]         -0.3244      0.115     -2.819      0.009      -0.560      -0.089
C(sector)[T.Consumer Defensive]        -0.2544      0.136     -1.868      0.072      -0.533       0.024
C(sector)[T.Energy]                     0.0090      0.124      0.073      0.942      -0.245       0.263
C(sector)[T.Healthcare]                 0.5693      0.092      6.206      0.000       0.382       0.757
C(sector)[T.Industrials]                0.0620      0.106      0.586      0.563      -0.154       0.278
C(sector)[T.Real Estate]                0.9759      0.139      7.041      0.000       0.692       1.259
C(sector)[T.Technology]                 0.6069      0.143      4.232      0.000       0.314       0.900
C(sector)[T.Utilities]                  0.7496      0.128      5.861      0.000       0.488       1.011
size                                   -0.2047      0.087     -2.356      0.025      -0.382      -0.027
leverage                                0.9919      0.113      8.807      0.000       0.762       1.222
roa                                     1.4625      0.451      3.240      0.003       0.539       2.386
growth                                  0.5408      0.050     10.874      0.000       0.439       0.643
corruption_avg5                         0.1218      0.152      0.800      0.430      -0.190       0.433
growth_avg5                             0.1996      0.036      5.495      0.000       0.125       0.274
inflation_avg5                         -0.0089      0.002     -3.637      0.001      -0.014      -0.004
ln_gdppc_avg5                           0.1016      0.136      0.748      0.461      -0.176       0.379
end_2026_05                             0.0187      0.316      0.059      0.953      -0.627       0.665
end_2026_07                            -0.2872      0.115     -2.498      0.018      -0.522      -0.052
end_2026_08                            -0.4575      0.080     -5.753      0.000      -0.620      -0.295
rebuilt                                 0.6152      0.246      2.503      0.018       0.112       1.118
==============================================================================
Omnibus:                       26.624   Durbin-Watson:                   1.882
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               35.128
Skew:                           0.082   Prob(JB):                     2.36e-08
Kurtosis:                       3.407   Cond. No.                     1.03e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.03e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 28. ROBUST without the United States | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.275
Model:                            OLS   Adj. R-squared:                  0.271
Method:                 Least Squares   F-statistic:                     622.2
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.08e-33
Time:                        10:46:20   Log-Likelihood:                -6210.0
No. Observations:                4373   AIC:                         1.247e+04
Df Residuals:                    4350   BIC:                         1.261e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.3538      2.377      1.411      0.169      -1.507       8.215
C(sector)[T.Communication Services]     0.2304      0.104      2.224      0.034       0.019       0.442
C(sector)[T.Consumer Cyclical]         -0.3279      0.116     -2.835      0.008      -0.564      -0.091
C(sector)[T.Consumer Defensive]        -0.2578      0.136     -1.892      0.069      -0.537       0.021
C(sector)[T.Energy]                     0.0109      0.123      0.089      0.929      -0.240       0.262
C(sector)[T.Healthcare]                 0.5600      0.092      6.072      0.000       0.371       0.749
C(sector)[T.Industrials]                0.0603      0.106      0.568      0.575      -0.157       0.277
C(sector)[T.Real Estate]                0.9711      0.140      6.928      0.000       0.684       1.258
C(sector)[T.Technology]                 0.6018      0.145      4.155      0.000       0.306       0.898
C(sector)[T.Utilities]                  0.7516      0.129      5.840      0.000       0.488       1.015
size                                   -0.2059      0.087     -2.375      0.024      -0.383      -0.029
leverage                                0.9644      0.119      8.113      0.000       0.721       1.208
roa                                     1.4166      0.459      3.089      0.004       0.479       2.354
growth                                  0.5414      0.051     10.704      0.000       0.438       0.645
corruption_avg5                         0.1339      0.149      0.901      0.375      -0.170       0.438
growth_avg5                             0.2189      0.039      5.566      0.000       0.138       0.299
inflation_avg5                         -0.0098      0.002     -3.943      0.000      -0.015      -0.005
ln_gdppc_avg5                           0.0690      0.133      0.520      0.607      -0.203       0.341
disclosure_last                        -0.0344      0.016     -2.144      0.041      -0.067      -0.002
end_2026_05                             0.0318      0.325      0.098      0.923      -0.632       0.696
end_2026_07                            -0.2752      0.117     -2.360      0.025      -0.514      -0.037
end_2026_08                            -0.4540      0.078     -5.787      0.000      -0.614      -0.294
rebuilt                                 0.6176      0.245      2.525      0.017       0.117       1.118
==============================================================================
Omnibus:                       28.787   Durbin-Watson:                   1.882
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               37.925
Skew:                           0.092   Prob(JB):                     5.82e-09
Kurtosis:                       3.418   Cond. No.                     1.14e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.14e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 29. ROBUST without the United States | EV/Sales | H2b (M5)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.318
Model:                            OLS   Adj. R-squared:                  0.307
Method:                 Least Squares   F-statistic:                     456.7
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           7.53e-31
Time:                        10:46:20   Log-Likelihood:                -3921.3
No. Observations:                2958   AIC:                             7941.
Df Residuals:                    2909   BIC:                             8234.
Df Model:                          48                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               5.2234      1.296      4.030      0.000       2.572       7.874
C(sector)[T.Communication Services]     0.0632      0.113      0.559      0.580      -0.168       0.294
C(sector)[T.Consumer Cyclical]         -0.5701      0.097     -5.848      0.000      -0.769      -0.371
C(sector)[T.Consumer Defensive]        -0.4122      0.120     -3.421      0.002      -0.659      -0.166
C(sector)[T.Energy]                    -0.1966      0.100     -1.959      0.060      -0.402       0.009
C(sector)[T.Healthcare]                 0.3105      0.093      3.344      0.002       0.121       0.500
C(sector)[T.Industrials]               -0.0821      0.089     -0.920      0.365      -0.265       0.100
C(sector)[T.Real Estate]                0.6726      0.174      3.864      0.001       0.317       1.029
C(sector)[T.Technology]                 0.4300      0.117      3.671      0.001       0.190       0.670
C(sector)[T.Utilities]                  0.6897      0.127      5.448      0.000       0.431       0.949
C(iso3)[T.BRA]                         -0.2264      0.076     -2.972      0.006      -0.382      -0.071
C(iso3)[T.CAN]                          0.3834      0.084      4.544      0.000       0.211       0.556
C(iso3)[T.CHE]                          0.5297      0.098      5.396      0.000       0.329       0.730
C(iso3)[T.CHN]                          0.3665      0.039      9.337      0.000       0.286       0.447
C(iso3)[T.DEU]                         -0.2051      0.089     -2.303      0.029      -0.387      -0.023
C(iso3)[T.DNK]                          0.1404      0.066      2.122      0.042       0.005       0.276
C(iso3)[T.ESP]                         -0.1559      0.106     -1.474      0.151      -0.372       0.060
C(iso3)[T.FIN]                         -0.0471      0.060     -0.787      0.438      -0.170       0.075
C(iso3)[T.FRA]                          0.0259      0.124      0.209      0.836      -0.228       0.280
C(iso3)[T.GBR]                          0.1414      0.101      1.402      0.171      -0.065       0.348
C(iso3)[T.GRC]                         -0.0631      0.051     -1.249      0.221      -0.167       0.040
C(iso3)[T.HKG]                          0.1210      0.119      1.021      0.316      -0.121       0.363
C(iso3)[T.IDN]                         -0.4711      0.049     -9.694      0.000      -0.570      -0.372
C(iso3)[T.IND]                          0.5230      0.072      7.229      0.000       0.375       0.671
C(iso3)[T.IRL]                          0.3835      0.158      2.424      0.022       0.060       0.707
C(iso3)[T.ISR]                          0.6346      0.052     12.218      0.000       0.528       0.741
C(iso3)[T.ITA]                         -0.0132      0.084     -0.157      0.876      -0.185       0.158
C(iso3)[T.JPN]                         -0.0516      0.046     -1.133      0.267      -0.145       0.042
C(iso3)[T.KOR]                         -0.4542      0.027    -16.995      0.000      -0.509      -0.400
C(iso3)[T.MEX]                          0.1925      0.108      1.775      0.086      -0.029       0.414
C(iso3)[T.MYS]                         -0.0324      0.029     -1.121      0.272      -0.091       0.027
C(iso3)[T.NLD]                          0.3110      0.112      2.773      0.010       0.082       0.540
C(iso3)[T.NOR]                          0.2139      0.051      4.211      0.000       0.110       0.318
C(iso3)[T.SAU]                          0.2604      0.045      5.843      0.000       0.169       0.352
C(iso3)[T.SGP]                          0.1654      0.053      3.139      0.004       0.058       0.273
C(iso3)[T.SWE]                          0.3029      0.066      4.561      0.000       0.167       0.439
C(iso3)[T.THA]                         -0.2862      0.057     -5.055      0.000      -0.402      -0.170
C(iso3)[T.TUR]                         -0.2976      0.029    -10.111      0.000      -0.358      -0.237
C(iso3)[T.ZAF]                         -0.3475      0.063     -5.486      0.000      -0.477      -0.218
size                                   -0.2532      0.056     -4.518      0.000      -0.368      -0.139
leverage                                0.8956      0.134      6.705      0.000       0.622       1.169
roa                                     1.5980      0.426      3.753      0.001       0.727       2.469
growth                                  0.6205      0.049     12.741      0.000       0.521       0.720
ln_analysts                             0.2974      0.075      3.952      0.000       0.144       0.451
ln_dispersion                           0.0244      0.034      0.725      0.474      -0.044       0.093
end_2026_05                            -0.1620      0.428     -0.378      0.708      -1.038       0.714
end_2026_07                            -0.2945      0.134     -2.206      0.035      -0.568      -0.021
end_2026_08                            -0.2916      0.061     -4.783      0.000      -0.416      -0.167
rebuilt                                 0.3448      0.208      1.656      0.108      -0.081       0.771
==============================================================================
Omnibus:                       59.149   Durbin-Watson:                   1.934
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              109.823
Skew:                           0.124   Prob(JB):                     1.42e-24
Kurtosis:                       3.911   Cond. No.                         602.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 30. ROBUST macro last values | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.262
Model:                            OLS   Adj. R-squared:                  0.259
Method:                 Least Squares   F-statistic:                     925.7
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.35e-36
Time:                        10:46:21   Log-Likelihood:                -7630.9
No. Observations:                5413   AIC:                         1.531e+04
Df Residuals:                    5391   BIC:                         1.545e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.5004      1.601     -0.313      0.757      -3.770       2.769
C(sector)[T.Communication Services]     0.2847      0.104      2.732      0.010       0.072       0.498
C(sector)[T.Consumer Cyclical]         -0.3351      0.100     -3.347      0.002      -0.540      -0.131
C(sector)[T.Consumer Defensive]        -0.2723      0.128     -2.120      0.042      -0.535      -0.010
C(sector)[T.Energy]                     0.0194      0.108      0.179      0.859      -0.202       0.241
C(sector)[T.Healthcare]                 0.5367      0.090      5.962      0.000       0.353       0.720
C(sector)[T.Industrials]                0.0727      0.095      0.767      0.449      -0.121       0.266
C(sector)[T.Real Estate]                0.8785      0.144      6.081      0.000       0.583       1.173
C(sector)[T.Technology]                 0.6336      0.116      5.457      0.000       0.396       0.871
C(sector)[T.Utilities]                  0.7740      0.116      6.680      0.000       0.537       1.011
size                                   -0.1811      0.079     -2.289      0.029      -0.343      -0.020
leverage                                0.8110      0.139      5.854      0.000       0.528       1.094
roa                                     1.1647      0.334      3.492      0.002       0.484       1.846
growth                                  0.6110      0.077      7.949      0.000       0.454       0.768
corruption_last                        -0.3341      0.097     -3.446      0.002      -0.532      -0.136
growth_last                             0.1071      0.038      2.845      0.008       0.030       0.184
inflation_last                         -0.0181      0.005     -3.856      0.001      -0.028      -0.008
ln_gdppc_last                           0.4517      0.074      6.136      0.000       0.301       0.602
end_2026_05                            -0.1347      0.221     -0.610      0.546      -0.586       0.316
end_2026_07                             0.0639      0.127      0.503      0.618      -0.195       0.323
end_2026_08                            -0.4155      0.076     -5.466      0.000      -0.571      -0.260
rebuilt                                 0.2165      0.116      1.874      0.071      -0.019       0.452
==============================================================================
Omnibus:                       45.388   Durbin-Watson:                   1.888
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               68.188
Skew:                           0.064   Prob(JB):                     1.56e-15
Kurtosis:                       3.535   Cond. No.                         614.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 31. ROBUST macro last values | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.262
Model:                            OLS   Adj. R-squared:                  0.259
Method:                 Least Squares   F-statistic:                     1043.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.77e-37
Time:                        10:46:21   Log-Likelihood:                -7629.6
No. Observations:                5413   AIC:                         1.531e+04
Df Residuals:                    5390   BIC:                         1.546e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.2554      1.694     -0.151      0.881      -3.714       3.204
C(sector)[T.Communication Services]     0.2829      0.104      2.713      0.011       0.070       0.496
C(sector)[T.Consumer Cyclical]         -0.3370      0.100     -3.362      0.002      -0.542      -0.132
C(sector)[T.Consumer Defensive]        -0.2745      0.128     -2.136      0.041      -0.537      -0.012
C(sector)[T.Energy]                     0.0212      0.108      0.197      0.845      -0.199       0.241
C(sector)[T.Healthcare]                 0.5324      0.089      5.996      0.000       0.351       0.714
C(sector)[T.Industrials]                0.0714      0.095      0.752      0.458      -0.122       0.265
C(sector)[T.Real Estate]                0.8735      0.142      6.136      0.000       0.583       1.164
C(sector)[T.Technology]                 0.6313      0.116      5.419      0.000       0.393       0.869
C(sector)[T.Utilities]                  0.7737      0.116      6.659      0.000       0.536       1.011
size                                   -0.1816      0.079     -2.294      0.029      -0.343      -0.020
leverage                                0.8026      0.136      5.900      0.000       0.525       1.080
roa                                     1.1494      0.336      3.419      0.002       0.463       1.836
growth                                  0.6115      0.077      7.936      0.000       0.454       0.769
corruption_last                        -0.3368      0.098     -3.443      0.002      -0.537      -0.137
growth_last                             0.1161      0.045      2.582      0.015       0.024       0.208
inflation_last                         -0.0183      0.005     -3.841      0.001      -0.028      -0.009
ln_gdppc_last                           0.4424      0.074      5.970      0.000       0.291       0.594
disclosure_last                        -0.0187      0.030     -0.632      0.532      -0.079       0.042
end_2026_05                            -0.1303      0.223     -0.584      0.563      -0.586       0.325
end_2026_07                             0.0672      0.127      0.529      0.601      -0.192       0.327
end_2026_08                            -0.4164      0.076     -5.499      0.000      -0.571      -0.262
rebuilt                                 0.2176      0.116      1.878      0.070      -0.019       0.454
==============================================================================
Omnibus:                       46.380   Durbin-Watson:                   1.887
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               69.707
Skew:                           0.068   Prob(JB):                     7.30e-16
Kurtosis:                       3.539   Cond. No.                         712.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 32. ROBUST developed markets only | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.309
Model:                            OLS   Adj. R-squared:                  0.304
Method:                 Least Squares   F-statistic:                     594.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           2.56e-21
Time:                        10:46:22   Log-Likelihood:                -3562.2
No. Observations:                2708   AIC:                             7168.
Df Residuals:                    2686   BIC:                             7298.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -5.1037      1.441     -3.541      0.002      -8.132      -2.075
C(sector)[T.Communication Services]     0.2613      0.147      1.778      0.092      -0.047       0.570
C(sector)[T.Consumer Cyclical]         -0.3024      0.145     -2.090      0.051      -0.606       0.002
C(sector)[T.Consumer Defensive]        -0.4251      0.145     -2.934      0.009      -0.729      -0.121
C(sector)[T.Energy]                    -0.0205      0.084     -0.244      0.810      -0.197       0.156
C(sector)[T.Healthcare]                 0.4197      0.099      4.229      0.001       0.211       0.628
C(sector)[T.Industrials]               -0.0361      0.143     -0.252      0.804      -0.337       0.265
C(sector)[T.Real Estate]                0.9345      0.233      4.019      0.001       0.446       1.423
C(sector)[T.Technology]                 0.5177      0.126      4.119      0.001       0.254       0.782
C(sector)[T.Utilities]                  0.7268      0.155      4.682      0.000       0.401       1.053
size                                   -0.0439      0.020     -2.248      0.037      -0.085      -0.003
leverage                                0.6644      0.136      4.876      0.000       0.378       0.951
roa                                     1.4555      0.713      2.040      0.056      -0.043       2.954
growth                                  0.7541      0.085      8.882      0.000       0.576       0.932
corruption_avg5                         0.0145      0.098      0.148      0.884      -0.192       0.221
growth_avg5                             0.0802      0.058      1.372      0.187      -0.043       0.203
inflation_avg5                          0.0715      0.040      1.802      0.088      -0.012       0.155
ln_gdppc_avg5                           0.5300      0.136      3.898      0.001       0.244       0.816
end_2026_05                             0.0183      0.268      0.068      0.946      -0.545       0.582
end_2026_07                             0.0651      0.095      0.684      0.503      -0.135       0.265
end_2026_08                            -0.3251      0.045     -7.236      0.000      -0.419      -0.231
rebuilt                                 0.0485      0.040      1.215      0.240      -0.035       0.132
==============================================================================
Omnibus:                       84.056   Durbin-Watson:                   1.843
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              188.593
Skew:                           0.155   Prob(JB):                     1.12e-41
Kurtosis:                       4.255   Cond. No.                     1.26e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.26e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 33. ROBUST developed markets only | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.311
Model:                            OLS   Adj. R-squared:                  0.305
Method:                 Least Squares   F-statistic:                     1213.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.21e-24
Time:                        10:46:22   Log-Likelihood:                -3559.4
No. Observations:                2708   AIC:                             7165.
Df Residuals:                    2685   BIC:                             7301.
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -3.7499      1.405     -2.670      0.016      -6.701      -0.799
C(sector)[T.Communication Services]     0.2602      0.147      1.771      0.094      -0.049       0.569
C(sector)[T.Consumer Cyclical]         -0.3025      0.144     -2.102      0.050      -0.605      -0.000
C(sector)[T.Consumer Defensive]        -0.4248      0.144     -2.957      0.008      -0.727      -0.123
C(sector)[T.Energy]                    -0.0177      0.083     -0.212      0.834      -0.193       0.157
C(sector)[T.Healthcare]                 0.4148      0.099      4.199      0.001       0.207       0.622
C(sector)[T.Industrials]               -0.0370      0.143     -0.259      0.799      -0.337       0.263
C(sector)[T.Real Estate]                0.9434      0.231      4.093      0.001       0.459       1.428
C(sector)[T.Technology]                 0.5147      0.126      4.079      0.001       0.250       0.780
C(sector)[T.Utilities]                  0.7329      0.155      4.727      0.000       0.407       1.059
size                                   -0.0438      0.020     -2.204      0.041      -0.086      -0.002
leverage                                0.6446      0.129      4.993      0.000       0.373       0.916
roa                                     1.4385      0.708      2.033      0.057      -0.048       2.925
growth                                  0.7505      0.086      8.734      0.000       0.570       0.931
corruption_avg5                         0.0396      0.095      0.416      0.682      -0.160       0.240
growth_avg5                             0.1080      0.058      1.852      0.080      -0.014       0.230
inflation_avg5                          0.0925      0.031      2.971      0.008       0.027       0.158
ln_gdppc_avg5                           0.4114      0.122      3.364      0.003       0.154       0.668
disclosure_last                        -0.0319      0.016     -2.021      0.058      -0.065       0.001
end_2026_05                             0.0223      0.271      0.082      0.935      -0.547       0.592
end_2026_07                             0.0694      0.094      0.740      0.469      -0.127       0.266
end_2026_08                            -0.3229      0.045     -7.217      0.000      -0.417      -0.229
rebuilt                                 0.0532      0.041      1.302      0.209      -0.033       0.139
==============================================================================
Omnibus:                       87.246   Durbin-Watson:                   1.842
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              196.084
Skew:                           0.167   Prob(JB):                     2.64e-43
Kurtosis:                       4.275   Cond. No.                     1.58e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.58e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 34. ROBUST developed markets only | EV/Sales | H2b (M5)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.345
Model:                            OLS   Adj. R-squared:                  0.335
Method:                 Least Squares   F-statistic:                     4330.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.53e-29
Time:                        10:46:22   Log-Likelihood:                -2891.4
No. Observations:                2337   AIC:                             5859.
Df Residuals:                    2299   BIC:                             6077.
Df Model:                          37                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.3095      0.436      7.588      0.000       2.393       4.226
C(sector)[T.Communication Services]     0.1660      0.119      1.392      0.181      -0.085       0.417
C(sector)[T.Consumer Cyclical]         -0.4307      0.116     -3.705      0.002      -0.675      -0.186
C(sector)[T.Consumer Defensive]        -0.4676      0.126     -3.701      0.002      -0.733      -0.202
C(sector)[T.Energy]                    -0.1025      0.061     -1.687      0.109      -0.230       0.025
C(sector)[T.Healthcare]                 0.2671      0.094      2.837      0.011       0.069       0.465
C(sector)[T.Industrials]               -0.0610      0.147     -0.416      0.682      -0.369       0.247
C(sector)[T.Real Estate]                0.8636      0.231      3.740      0.001       0.379       1.349
C(sector)[T.Technology]                 0.3890      0.114      3.419      0.003       0.150       0.628
C(sector)[T.Utilities]                  0.7623      0.144      5.275      0.000       0.459       1.066
C(iso3)[T.CAN]                          0.2460      0.031      7.815      0.000       0.180       0.312
C(iso3)[T.CHE]                          0.4596      0.051      8.962      0.000       0.352       0.567
C(iso3)[T.DEU]                         -0.3096      0.029    -10.857      0.000      -0.369      -0.250
C(iso3)[T.DNK]                          0.1338      0.037      3.629      0.002       0.056       0.211
C(iso3)[T.ESP]                         -0.3106      0.039     -7.964      0.000      -0.392      -0.229
C(iso3)[T.FIN]                         -0.0949      0.024     -4.029      0.001      -0.144      -0.045
C(iso3)[T.FRA]                         -0.1326      0.036     -3.709      0.002      -0.208      -0.058
C(iso3)[T.GBR]                          0.0029      0.027      0.108      0.915      -0.053       0.059
C(iso3)[T.HKG]                          0.0115      0.074      0.155      0.879      -0.144       0.167
C(iso3)[T.IRL]                          0.1787      0.048      3.756      0.001       0.079       0.279
C(iso3)[T.ISR]                          0.7155      0.048     15.003      0.000       0.615       0.816
C(iso3)[T.ITA]                         -0.1330      0.034     -3.916      0.001      -0.204      -0.062
C(iso3)[T.JPN]                         -0.0551      0.030     -1.852      0.081      -0.118       0.007
C(iso3)[T.NLD]                          0.1755      0.040      4.429      0.000       0.092       0.259
C(iso3)[T.NOR]                          0.2246      0.033      6.773      0.000       0.155       0.294
C(iso3)[T.SGP]                          0.0991      0.028      3.553      0.002       0.040       0.158
C(iso3)[T.SWE]                          0.2841      0.034      8.409      0.000       0.213       0.355
C(iso3)[T.USA]                          0.2719      0.033      8.210      0.000       0.202       0.341
size                                   -0.1854      0.025     -7.365      0.000      -0.238      -0.133
leverage                                0.5087      0.108      4.693      0.000       0.281       0.736
roa                                     1.1195      0.458      2.446      0.025       0.158       2.081
growth                                  0.7143      0.075      9.461      0.000       0.556       0.873
ln_analysts                             0.5105      0.058      8.788      0.000       0.388       0.633
ln_dispersion                          -0.0529      0.045     -1.182      0.253      -0.147       0.041
end_2026_05                             0.1362      0.286      0.476      0.640      -0.465       0.738
end_2026_07                            -0.0424      0.062     -0.681      0.504      -0.173       0.088
end_2026_08                            -0.2372      0.044     -5.413      0.000      -0.329      -0.145
rebuilt                                 0.0716      0.031      2.334      0.031       0.007       0.136
==============================================================================
Omnibus:                      117.416   Durbin-Watson:                   1.918
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              319.110
Skew:                           0.240   Prob(JB):                     5.08e-70
Kurtosis:                       4.745   Cond. No.                         459.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 35. ROBUST emerging markets only | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.326
Model:                            OLS   Adj. R-squared:                  0.321
Method:                 Least Squares   F-statistic:                -1.485e+13
Date:                Fri, 11 Dec 2026   Prob (F-statistic):               1.00
Time:                        10:46:22   Log-Likelihood:                -3837.7
No. Observations:                2705   AIC:                             7719.
Df Residuals:                    2683   BIC:                             7849.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.2792      1.434      2.984      0.012       1.123       7.435
C(sector)[T.Communication Services]     0.3030      0.092      3.310      0.007       0.102       0.505
C(sector)[T.Consumer Cyclical]         -0.3474      0.109     -3.201      0.008      -0.586      -0.109
C(sector)[T.Consumer Defensive]        -0.1705      0.094     -1.814      0.097      -0.377       0.036
C(sector)[T.Energy]                    -0.0109      0.189     -0.058      0.955      -0.427       0.405
C(sector)[T.Healthcare]                 0.5618      0.092      6.085      0.000       0.359       0.765
C(sector)[T.Industrials]                0.2301      0.062      3.721      0.003       0.094       0.366
C(sector)[T.Real Estate]                0.8736      0.099      8.782      0.000       0.655       1.093
C(sector)[T.Technology]                 0.7130      0.103      6.939      0.000       0.487       0.939
C(sector)[T.Utilities]                  0.8521      0.075     11.394      0.000       0.687       1.017
size                                   -0.3495      0.059     -5.943      0.000      -0.479      -0.220
leverage                                1.0443      0.167      6.272      0.000       0.678       1.411
roa                                     1.1114      0.572      1.945      0.078      -0.147       2.369
growth                                  0.5090      0.076      6.684      0.000       0.341       0.677
corruption_avg5                        -0.5100      0.124     -4.128      0.002      -0.782      -0.238
growth_avg5                             0.1749      0.015     11.726      0.000       0.142       0.208
inflation_avg5                         -0.0196      0.002     -8.637      0.000      -0.025      -0.015
ln_gdppc_avg5                           0.2900      0.126      2.308      0.041       0.014       0.567
end_2026_05                            -0.2068      0.060     -3.471      0.005      -0.338      -0.076
end_2026_07                            -0.3825      0.079     -4.829      0.001      -0.557      -0.208
end_2026_08                            -0.5466      0.104     -5.279      0.000      -0.775      -0.319
rebuilt                                 0.4128      0.404      1.022      0.329      -0.476       1.302
==============================================================================
Omnibus:                        9.893   Durbin-Watson:                   1.851
Prob(Omnibus):                  0.007   Jarque-Bera (JB):               12.671
Skew:                           0.001   Prob(JB):                      0.00177
Kurtosis:                       3.335   Cond. No.                     1.23e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.23e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 36. ROBUST emerging markets only | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.326
Model:                            OLS   Adj. R-squared:                  0.321
Method:                 Least Squares   F-statistic:                 8.401e+12
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.99e-69
Time:                        10:46:23   Log-Likelihood:                -3837.7
No. Observations:                2705   AIC:                             7721.
Df Residuals:                    2682   BIC:                             7857.
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.3165      1.417      3.045      0.011       1.197       7.436
C(sector)[T.Communication Services]     0.3026      0.092      3.291      0.007       0.100       0.505
C(sector)[T.Consumer Cyclical]         -0.3478      0.109     -3.201      0.008      -0.587      -0.109
C(sector)[T.Consumer Defensive]        -0.1707      0.094     -1.813      0.097      -0.378       0.037
C(sector)[T.Energy]                    -0.0113      0.189     -0.060      0.953      -0.427       0.404
C(sector)[T.Healthcare]                 0.5615      0.092      6.086      0.000       0.358       0.765
C(sector)[T.Industrials]                0.2299      0.062      3.720      0.003       0.094       0.366
C(sector)[T.Real Estate]                0.8728      0.100      8.744      0.000       0.653       1.093
C(sector)[T.Technology]                 0.7128      0.103      6.932      0.000       0.487       0.939
C(sector)[T.Utilities]                  0.8518      0.075     11.326      0.000       0.686       1.017
size                                   -0.3496      0.059     -5.946      0.000      -0.479      -0.220
leverage                                1.0423      0.169      6.180      0.000       0.671       1.413
roa                                     1.1075      0.577      1.921      0.081      -0.162       2.377
growth                                  0.5091      0.076      6.681      0.000       0.341       0.677
corruption_avg5                        -0.5084      0.123     -4.130      0.002      -0.779      -0.237
growth_avg5                             0.1771      0.021      8.473      0.000       0.131       0.223
inflation_avg5                         -0.0197      0.002     -8.558      0.000      -0.025      -0.015
ln_gdppc_avg5                           0.2889      0.124      2.330      0.040       0.016       0.562
disclosure_last                        -0.0038      0.017     -0.228      0.824      -0.040       0.033
end_2026_05                            -0.2064      0.060     -3.441      0.006      -0.339      -0.074
end_2026_07                            -0.3818      0.079     -4.846      0.001      -0.555      -0.208
end_2026_08                            -0.5459      0.104     -5.243      0.000      -0.775      -0.317
rebuilt                                 0.4138      0.404      1.024      0.328      -0.476       1.303
==============================================================================
Omnibus:                        9.858   Durbin-Watson:                   1.851
Prob(Omnibus):                  0.007   Jarque-Bera (JB):               12.619
Skew:                           0.001   Prob(JB):                      0.00182
Kurtosis:                       3.335   Cond. No.                     1.36e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.36e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 37. ROBUST emerging markets only | EV/Sales | H2b (M5)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.366
Model:                            OLS   Adj. R-squared:                  0.355
Method:                 Least Squares   F-statistic:                     135.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.30e-10
Time:                        10:46:23   Log-Likelihood:                -2196.2
No. Observations:                1635   AIC:                             4454.
Df Residuals:                    1604   BIC:                             4622.
Df Model:                          30                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               7.2481      1.298      5.585      0.000       4.392      10.104
C(sector)[T.Communication Services]     0.1079      0.183      0.589      0.568      -0.295       0.511
C(sector)[T.Consumer Cyclical]         -0.6848      0.091     -7.532      0.000      -0.885      -0.485
C(sector)[T.Consumer Defensive]        -0.3377      0.106     -3.183      0.009      -0.571      -0.104
C(sector)[T.Energy]                    -0.2830      0.174     -1.624      0.133      -0.666       0.100
C(sector)[T.Healthcare]                 0.2863      0.125      2.295      0.042       0.012       0.561
C(sector)[T.Industrials]                0.0819      0.093      0.880      0.398      -0.123       0.287
C(sector)[T.Real Estate]                0.4109      0.128      3.199      0.008       0.128       0.694
C(sector)[T.Technology]                 0.5569      0.080      6.998      0.000       0.382       0.732
C(sector)[T.Utilities]                  0.7966      0.157      5.084      0.000       0.452       1.141
C(iso3)[T.CHN]                          0.5198      0.065      7.941      0.000       0.376       0.664
C(iso3)[T.GRC]                          0.0471      0.057      0.825      0.427      -0.079       0.173
C(iso3)[T.IDN]                         -0.2650      0.059     -4.494      0.001      -0.395      -0.135
C(iso3)[T.IND]                          0.7250      0.042     17.181      0.000       0.632       0.818
C(iso3)[T.KOR]                         -0.3129      0.037     -8.567      0.000      -0.393      -0.232
C(iso3)[T.MEX]                          0.4736      0.112      4.245      0.001       0.228       0.719
C(iso3)[T.MYS]                          0.1398      0.053      2.636      0.023       0.023       0.257
C(iso3)[T.SAU]                          0.4202      0.048      8.776      0.000       0.315       0.526
C(iso3)[T.THA]                         -0.0936      0.020     -4.672      0.001      -0.138      -0.049
C(iso3)[T.TUR]                         -0.1599      0.063     -2.555      0.027      -0.298      -0.022
C(iso3)[T.ZAF]                         -0.1172      0.066     -1.764      0.106      -0.263       0.029
size                                   -0.3477      0.051     -6.885      0.000      -0.459      -0.237
leverage                                1.0999      0.195      5.644      0.000       0.671       1.529
roa                                     1.5342      0.434      3.535      0.005       0.579       2.489
growth                                  0.6063      0.047     13.017      0.000       0.504       0.709
ln_analysts                             0.2168      0.082      2.641      0.023       0.036       0.397
ln_dispersion                           0.0473      0.053      0.885      0.395      -0.070       0.165
end_2026_05                            -0.5065      0.077     -6.577      0.000      -0.676      -0.337
end_2026_07                            -0.4402      0.041    -10.777      0.000      -0.530      -0.350
end_2026_08                            -0.7382      0.136     -5.415      0.000      -1.038      -0.438
rebuilt                                 0.2786      0.461      0.604      0.558      -0.737       1.294
==============================================================================
Omnibus:                       18.183   Durbin-Watson:                   1.885
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               28.377
Skew:                          -0.061   Prob(JB):                     6.89e-07
Kurtosis:                       3.634   Cond. No.                         538.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 38. MULTILEVEL EV/EBITDA - M3

Relates to Appendix 4.

```
                     Mixed Linear Model Regression Results
===============================================================================
Model:                     MixedLM        Dependent Variable:        ln_dv     
No. Observations:          5030           Method:                    REML      
No. Groups:                31             Scale:                     0.5871    
Min. group size:           20             Log-Likelihood:            -5862.9997
Max. group size:           1586           Converged:                 Yes       
Mean group size:           162.3                                               
-------------------------------------------------------------------------------
                                    Coef.  Std.Err.    z    P>|z| [0.025 0.975]
-------------------------------------------------------------------------------
Intercept                            4.887    0.894   5.464 0.000  3.134  6.640
C(sector)[T.Communication Services] -0.017    0.058  -0.299 0.765 -0.131  0.097
C(sector)[T.Consumer Cyclical]      -0.080    0.044  -1.821 0.069 -0.166  0.006
C(sector)[T.Consumer Defensive]      0.069    0.051   1.363 0.173 -0.030  0.169
C(sector)[T.Energy]                 -0.346    0.061  -5.637 0.000 -0.466 -0.226
C(sector)[T.Healthcare]              0.323    0.047   6.849 0.000  0.230  0.415
C(sector)[T.Industrials]             0.175    0.039   4.453 0.000  0.098  0.251
C(sector)[T.Real Estate]             0.303    0.068   4.463 0.000  0.170  0.436
C(sector)[T.Technology]              0.658    0.043  15.337 0.000  0.574  0.742
C(sector)[T.Utilities]               0.092    0.061   1.502 0.133 -0.028  0.212
size                                -0.153    0.008 -18.000 0.000 -0.170 -0.136
leverage                             0.388    0.071   5.457 0.000  0.248  0.527
roa                                 -2.963    0.195 -15.188 0.000 -3.346 -2.581
growth                               0.397    0.034  11.762 0.000  0.331  0.463
corruption_avg5                      0.131    0.100   1.305 0.192 -0.066  0.327
growth_avg5                          0.092    0.028   3.257 0.001  0.036  0.147
inflation_avg5                      -0.008    0.005  -1.541 0.123 -0.018  0.002
ln_gdppc_avg5                        0.029    0.093   0.309 0.757 -0.153  0.211
end_2026_05                         -0.078    0.244  -0.319 0.750 -0.555  0.400
end_2026_07                          0.137    0.069   1.994 0.046  0.002  0.271
end_2026_08                         -0.081    0.075  -1.082 0.279 -0.229  0.066
rebuilt                              0.199    0.076   2.616 0.009  0.050  0.348
Group Var                            0.040    0.018                            
===============================================================================
```

## Extract 39. ROBUST without China | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.200
Model:                            OLS   Adj. R-squared:                  0.195
Method:                 Least Squares   F-statistic:                     70.88
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.65e-19
Time:                        10:46:35   Log-Likelihood:                -3752.2
No. Observations:                3444   AIC:                             7548.
Df Residuals:                    3422   BIC:                             7684.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.0351      1.277     -0.027      0.978      -2.647       2.577
C(sector)[T.Communication Services]    -0.0762      0.110     -0.690      0.496      -0.302       0.150
C(sector)[T.Consumer Cyclical]         -0.0381      0.091     -0.419      0.678      -0.224       0.148
C(sector)[T.Consumer Defensive]         0.0113      0.061      0.185      0.854      -0.114       0.137
C(sector)[T.Energy]                    -0.3500      0.097     -3.598      0.001      -0.549      -0.151
C(sector)[T.Healthcare]                 0.4157      0.060      6.940      0.000       0.293       0.538
C(sector)[T.Industrials]                0.1903      0.065      2.928      0.007       0.057       0.323
C(sector)[T.Real Estate]                0.3357      0.086      3.892      0.001       0.159       0.512
C(sector)[T.Technology]                 0.4890      0.078      6.278      0.000       0.330       0.648
C(sector)[T.Utilities]                  0.1759      0.087      2.028      0.052      -0.002       0.353
size                                   -0.0628      0.018     -3.589      0.001      -0.099      -0.027
leverage                                0.4073      0.268      1.520      0.139      -0.141       0.955
roa                                    -1.4415      0.390     -3.694      0.001      -2.239      -0.643
growth                                  0.3693      0.096      3.827      0.001       0.172       0.567
corruption_avg5                        -0.1233      0.135     -0.912      0.369      -0.400       0.153
growth_avg5                             0.0806      0.037      2.204      0.036       0.006       0.155
inflation_avg5                         -0.0061      0.003     -1.970      0.058      -0.013       0.000
ln_gdppc_avg5                           0.3296      0.131      2.508      0.018       0.061       0.598
end_2026_05                             0.1805      0.269      0.671      0.508      -0.370       0.731
end_2026_07                             0.2351      0.067      3.526      0.001       0.099       0.371
end_2026_08                             0.0151      0.070      0.215      0.831      -0.128       0.158
rebuilt                                 0.2213      0.107      2.065      0.048       0.002       0.441
==============================================================================
Omnibus:                      422.338   Durbin-Watson:                   1.867
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              972.180
Skew:                           0.723   Prob(JB):                    7.83e-212
Kurtosis:                       5.164   Cond. No.                         635.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 40. ROBUST without the United States | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.271
Model:                            OLS   Adj. R-squared:                  0.267
Method:                 Least Squares   F-statistic:                     54.65
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           6.28e-18
Time:                        10:46:36   Log-Likelihood:                -4829.0
No. Observations:                4078   AIC:                             9702.
Df Residuals:                    4056   BIC:                             9841.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               6.3891      1.726      3.701      0.001       2.859       9.919
C(sector)[T.Communication Services]    -0.0866      0.106     -0.820      0.419      -0.302       0.129
C(sector)[T.Consumer Cyclical]         -0.1335      0.070     -1.907      0.066      -0.277       0.010
C(sector)[T.Consumer Defensive]         0.0468      0.056      0.841      0.407      -0.067       0.160
C(sector)[T.Energy]                    -0.3257      0.065     -5.000      0.000      -0.459      -0.192
C(sector)[T.Healthcare]                 0.2939      0.072      4.096      0.000       0.147       0.441
C(sector)[T.Industrials]                0.1598      0.041      3.868      0.001       0.075       0.244
C(sector)[T.Real Estate]                0.2679      0.087      3.091      0.004       0.091       0.445
C(sector)[T.Technology]                 0.6925      0.143      4.845      0.000       0.400       0.985
C(sector)[T.Utilities]                  0.0882      0.097      0.906      0.372      -0.111       0.287
size                                   -0.1716      0.067     -2.561      0.016      -0.309      -0.035
leverage                                0.4995      0.121      4.116      0.000       0.251       0.748
roa                                    -3.4074      1.097     -3.106      0.004      -5.651      -1.164
growth                                  0.3375      0.051      6.582      0.000       0.233       0.442
corruption_avg5                         0.2412      0.105      2.287      0.030       0.025       0.457
growth_avg5                             0.1600      0.023      7.008      0.000       0.113       0.207
inflation_avg5                         -0.0135      0.003     -4.484      0.000      -0.020      -0.007
ln_gdppc_avg5                          -0.1023      0.111     -0.918      0.366      -0.330       0.126
end_2026_05                             0.1422      0.372      0.382      0.705      -0.619       0.903
end_2026_07                            -0.0016      0.121     -0.013      0.989      -0.248       0.245
end_2026_08                            -0.0514      0.071     -0.727      0.473      -0.196       0.093
rebuilt                                 0.4068      0.149      2.731      0.011       0.102       0.712
==============================================================================
Omnibus:                      257.676   Durbin-Watson:                   1.865
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              404.969
Skew:                           0.513   Prob(JB):                     1.15e-88
Kurtosis:                       4.154   Cond. No.                     1.02e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.02e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 41. ROBUST macro last values | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.255
Model:                            OLS   Adj. R-squared:                  0.252
Method:                 Least Squares   F-statistic:                     107.0
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.15e-22
Time:                        10:46:37   Log-Likelihood:                -5887.1
No. Observations:                5030   AIC:                         1.182e+04
Df Residuals:                    5008   BIC:                         1.196e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               1.7104      1.373      1.245      0.223      -1.095       4.515
C(sector)[T.Communication Services]    -0.0480      0.092     -0.524      0.604      -0.235       0.139
C(sector)[T.Consumer Cyclical]         -0.0964      0.074     -1.294      0.205      -0.248       0.056
C(sector)[T.Consumer Defensive]         0.0329      0.050      0.660      0.514      -0.069       0.135
C(sector)[T.Energy]                    -0.3493      0.076     -4.610      0.000      -0.504      -0.195
C(sector)[T.Healthcare]                 0.3207      0.066      4.844      0.000       0.186       0.456
C(sector)[T.Industrials]                0.1649      0.037      4.476      0.000       0.090       0.240
C(sector)[T.Real Estate]                0.2310      0.076      3.025      0.005       0.075       0.387
C(sector)[T.Technology]                 0.6707      0.123      5.473      0.000       0.420       0.921
C(sector)[T.Utilities]                  0.0627      0.070      0.896      0.378      -0.080       0.206
size                                   -0.1497      0.063     -2.377      0.024      -0.278      -0.021
leverage                                0.3607      0.171      2.115      0.043       0.012       0.709
roa                                    -2.9929      0.932     -3.213      0.003      -4.895      -1.090
growth                                  0.3857      0.055      7.010      0.000       0.273       0.498
corruption_last                        -0.2795      0.079     -3.548      0.001      -0.440      -0.119
growth_last                             0.0987      0.035      2.833      0.008       0.028       0.170
inflation_last                         -0.0232      0.005     -4.563      0.000      -0.034      -0.013
ln_gdppc_last                           0.3800      0.073      5.225      0.000       0.231       0.529
end_2026_05                             0.0049      0.214      0.023      0.982      -0.433       0.443
end_2026_07                             0.2007      0.063      3.162      0.004       0.071       0.330
end_2026_08                            -0.0322      0.058     -0.553      0.584      -0.151       0.087
rebuilt                                 0.2589      0.107      2.430      0.021       0.041       0.476
==============================================================================
Omnibus:                      343.223   Durbin-Watson:                   1.878
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              568.495
Skew:                           0.528   Prob(JB):                    3.57e-124
Kurtosis:                       4.263   Cond. No.                         618.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 42. ROBUST developed markets only | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.216
Model:                            OLS   Adj. R-squared:                  0.209
Method:                 Least Squares   F-statistic:                     199.5
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.48e-17
Time:                        10:46:38   Log-Likelihood:                -2595.5
No. Observations:                2557   AIC:                             5235.
Df Residuals:                    2535   BIC:                             5364.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -2.5703      1.059     -2.427      0.026      -4.795      -0.346
C(sector)[T.Communication Services]     0.0220      0.096      0.229      0.821      -0.180       0.224
C(sector)[T.Consumer Cyclical]          0.0655      0.068      0.963      0.348      -0.077       0.209
C(sector)[T.Consumer Defensive]         0.0398      0.061      0.657      0.520      -0.088       0.167
C(sector)[T.Energy]                    -0.3712      0.142     -2.620      0.017      -0.669      -0.074
C(sector)[T.Healthcare]                 0.3885      0.071      5.467      0.000       0.239       0.538
C(sector)[T.Industrials]                0.1687      0.077      2.181      0.043       0.006       0.331
C(sector)[T.Real Estate]                0.4520      0.096      4.689      0.000       0.250       0.655
C(sector)[T.Technology]                 0.5111      0.087      5.844      0.000       0.327       0.695
C(sector)[T.Utilities]                  0.1358      0.114      1.189      0.250      -0.104       0.376
size                                   -0.0427      0.013     -3.215      0.005      -0.071      -0.015
leverage                                0.2478      0.282      0.879      0.391      -0.344       0.840
roa                                    -1.4639      0.516     -2.838      0.011      -2.548      -0.380
growth                                  0.4082      0.129      3.163      0.005       0.137       0.679
corruption_avg5                        -0.2438      0.087     -2.791      0.012      -0.427      -0.060
growth_avg5                            -0.0269      0.032     -0.830      0.418      -0.095       0.041
inflation_avg5                          0.0316      0.032      0.996      0.332      -0.035       0.098
ln_gdppc_avg5                           0.5525      0.111      5.000      0.000       0.320       0.785
end_2026_05                             0.1234      0.255      0.483      0.635      -0.413       0.660
end_2026_07                             0.1525      0.042      3.669      0.002       0.065       0.240
end_2026_08                            -0.0324      0.070     -0.464      0.648      -0.179       0.115
rebuilt                                 0.1233      0.064      1.924      0.070      -0.011       0.258
==============================================================================
Omnibus:                      349.896   Durbin-Watson:                   1.902
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              895.388
Skew:                           0.758   Prob(JB):                    3.71e-195
Kurtosis:                       5.471   Cond. No.                     1.25e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.25e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 43. ROBUST emerging markets only | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.376
Model:                            OLS   Adj. R-squared:                  0.370
Method:                 Least Squares   F-statistic:                 2.830e+12
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           6.99e-67
Time:                        10:46:39   Log-Likelihood:                -3010.8
No. Observations:                2473   AIC:                             6066.
Df Residuals:                    2451   BIC:                             6194.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               6.4241      1.595      4.027      0.002       2.913       9.935
C(sector)[T.Communication Services]    -0.0879      0.146     -0.601      0.560      -0.410       0.234
C(sector)[T.Consumer Cyclical]         -0.2511      0.053     -4.724      0.001      -0.368      -0.134
C(sector)[T.Consumer Defensive]         0.0766      0.051      1.505      0.160      -0.035       0.189
C(sector)[T.Energy]                    -0.2376      0.060     -3.953      0.002      -0.370      -0.105
C(sector)[T.Healthcare]                 0.2319      0.091      2.557      0.027       0.032       0.431
C(sector)[T.Industrials]                0.2080      0.080      2.600      0.025       0.032       0.384
C(sector)[T.Real Estate]                0.1188      0.107      1.111      0.290      -0.117       0.354
C(sector)[T.Technology]                 0.8007      0.110      7.278      0.000       0.559       1.043
C(sector)[T.Utilities]                  0.0737      0.098      0.752      0.468      -0.142       0.289
size                                   -0.2798      0.051     -5.537      0.000      -0.391      -0.169
leverage                                0.4104      0.148      2.771      0.018       0.084       0.736
roa                                    -4.7874      0.763     -6.275      0.000      -6.466      -3.108
growth                                  0.4071      0.065      6.255      0.000       0.264       0.550
corruption_avg5                        -0.2117      0.123     -1.716      0.114      -0.483       0.060
growth_avg5                             0.1811      0.023      7.874      0.000       0.130       0.232
inflation_avg5                         -0.0210      0.003     -7.960      0.000      -0.027      -0.015
ln_gdppc_avg5                           0.1451      0.135      1.076      0.305      -0.152       0.442
end_2026_05                            -0.2366      0.046     -5.122      0.000      -0.338      -0.135
end_2026_07                            -0.2718      0.131     -2.083      0.061      -0.559       0.015
end_2026_08                            -0.3436      0.363     -0.947      0.364      -1.142       0.455
rebuilt                                 0.0428      0.199      0.215      0.834      -0.396       0.481
==============================================================================
Omnibus:                      108.671   Durbin-Watson:                   1.927
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              150.014
Skew:                           0.424   Prob(JB):                     2.66e-33
Kurtosis:                       3.857   Cond. No.                     1.22e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.22e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 44. MULTILEVEL P/E - M3

Relates to Appendix 4.

```
                     Mixed Linear Model Regression Results
===============================================================================
Model:                     MixedLM        Dependent Variable:        ln_dv     
No. Observations:          4555           Method:                    REML      
No. Groups:                31             Scale:                     0.5896    
Min. group size:           20             Log-Likelihood:            -5327.5621
Max. group size:           1418           Converged:                 Yes       
Mean group size:           146.9                                               
-------------------------------------------------------------------------------
                                    Coef.  Std.Err.    z    P>|z| [0.025 0.975]
-------------------------------------------------------------------------------
Intercept                            6.137    1.060   5.789 0.000  4.059  8.215
C(sector)[T.Communication Services]  0.125    0.062   2.002 0.045  0.003  0.246
C(sector)[T.Consumer Cyclical]      -0.004    0.047  -0.074 0.941 -0.096  0.089
C(sector)[T.Consumer Defensive]      0.098    0.054   1.807 0.071 -0.008  0.204
C(sector)[T.Energy]                 -0.204    0.065  -3.156 0.002 -0.330 -0.077
C(sector)[T.Healthcare]              0.238    0.050   4.755 0.000  0.140  0.336
C(sector)[T.Industrials]             0.123    0.042   2.936 0.003  0.041  0.206
C(sector)[T.Real Estate]            -0.175    0.073  -2.398 0.016 -0.318 -0.032
C(sector)[T.Technology]              0.573    0.046  12.470 0.000  0.483  0.663
C(sector)[T.Utilities]              -0.027    0.065  -0.407 0.684 -0.155  0.102
size                                -0.169    0.009 -18.744 0.000 -0.186 -0.151
leverage                            -0.253    0.075  -3.363 0.001 -0.401 -0.106
roa                                 -6.389    0.222 -28.722 0.000 -6.825 -5.953
growth                               0.413    0.036  11.579 0.000  0.343  0.483
corruption_avg5                      0.114    0.119   0.957 0.339 -0.120  0.348
growth_avg5                          0.089    0.033   2.648 0.008  0.023  0.154
inflation_avg5                      -0.005    0.007  -0.803 0.422 -0.018  0.008
ln_gdppc_avg5                        0.053    0.110   0.479 0.632 -0.164  0.269
end_2026_05                         -0.106    0.244  -0.433 0.665 -0.584  0.373
end_2026_07                          0.025    0.071   0.356 0.722 -0.114  0.164
end_2026_08                         -0.046    0.079  -0.586 0.558 -0.201  0.109
rebuilt                              0.216    0.079   2.742 0.006  0.062  0.371
Group Var                            0.063    0.027                            
===============================================================================
```

## Extract 45. ROBUST without China | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.209
Model:                            OLS   Adj. R-squared:                  0.204
Method:                 Least Squares   F-statistic:                     164.6
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.06e-24
Time:                        10:46:51   Log-Likelihood:                -3570.7
No. Observations:                3137   AIC:                             7185.
Df Residuals:                    3115   BIC:                             7319.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               1.4847      1.102      1.347      0.188      -0.770       3.739
C(sector)[T.Communication Services]     0.1227      0.085      1.436      0.162      -0.052       0.297
C(sector)[T.Consumer Cyclical]          0.0224      0.083      0.269      0.790      -0.148       0.193
C(sector)[T.Consumer Defensive]         0.0624      0.076      0.821      0.418      -0.093       0.218
C(sector)[T.Energy]                    -0.2179      0.102     -2.142      0.041      -0.426      -0.010
C(sector)[T.Healthcare]                 0.2947      0.052      5.652      0.000       0.188       0.401
C(sector)[T.Industrials]                0.1504      0.076      1.991      0.056      -0.004       0.305
C(sector)[T.Real Estate]               -0.2183      0.098     -2.237      0.033      -0.418      -0.019
C(sector)[T.Technology]                 0.4316      0.051      8.494      0.000       0.328       0.535
C(sector)[T.Utilities]                 -0.0238      0.085     -0.279      0.782      -0.198       0.151
size                                   -0.0854      0.013     -6.708      0.000      -0.111      -0.059
leverage                               -0.1785      0.146     -1.224      0.231      -0.477       0.120
roa                                    -4.7329      0.449    -10.544      0.000      -5.651      -3.815
growth                                  0.4350      0.083      5.268      0.000       0.266       0.604
corruption_avg5                        -0.0757      0.136     -0.556      0.582      -0.354       0.203
growth_avg5                             0.1205      0.040      3.017      0.005       0.039       0.202
inflation_avg5                         -0.0038      0.004     -1.058      0.299      -0.011       0.004
ln_gdppc_avg5                           0.3148      0.116      2.719      0.011       0.078       0.552
end_2026_05                             0.1886      0.340      0.554      0.584      -0.508       0.885
end_2026_07                             0.1135      0.062      1.832      0.077      -0.013       0.240
end_2026_08                            -0.0089      0.109     -0.081      0.936      -0.233       0.215
rebuilt                                 0.2501      0.110      2.276      0.030       0.025       0.475
==============================================================================
Omnibus:                      456.344   Durbin-Watson:                   1.820
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              929.070
Skew:                           0.882   Prob(JB):                    1.80e-202
Kurtosis:                       4.999   Cond. No.                         629.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 46. ROBUST without the United States | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.301
Model:                            OLS   Adj. R-squared:                  0.297
Method:                 Least Squares   F-statistic:                     159.6
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.64e-24
Time:                        10:46:52   Log-Likelihood:                -4401.4
No. Observations:                3700   AIC:                             8847.
Df Residuals:                    3678   BIC:                             8984.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               6.5219      1.857      3.513      0.001       2.725      10.319
C(sector)[T.Communication Services]     0.0723      0.075      0.968      0.341      -0.081       0.225
C(sector)[T.Consumer Cyclical]         -0.0516      0.074     -0.694      0.493      -0.204       0.101
C(sector)[T.Consumer Defensive]         0.0341      0.058      0.590      0.560      -0.084       0.152
C(sector)[T.Energy]                    -0.1819      0.094     -1.938      0.062      -0.374       0.010
C(sector)[T.Healthcare]                 0.1884      0.054      3.516      0.001       0.079       0.298
C(sector)[T.Industrials]                0.0531      0.053      1.000      0.326      -0.056       0.162
C(sector)[T.Real Estate]               -0.2530      0.094     -2.678      0.012      -0.446      -0.060
C(sector)[T.Technology]                 0.5782      0.113      5.109      0.000       0.347       0.810
C(sector)[T.Utilities]                 -0.0417      0.066     -0.632      0.533      -0.177       0.093
size                                   -0.1766      0.061     -2.881      0.007      -0.302      -0.051
leverage                               -0.1704      0.094     -1.810      0.081      -0.363       0.022
roa                                    -6.7607      1.142     -5.919      0.000      -9.097      -4.425
growth                                  0.3667      0.039      9.479      0.000       0.288       0.446
corruption_avg5                         0.1972      0.136      1.451      0.157      -0.081       0.475
growth_avg5                             0.1806      0.031      5.812      0.000       0.117       0.244
inflation_avg5                         -0.0092      0.002     -3.999      0.000      -0.014      -0.004
ln_gdppc_avg5                          -0.0018      0.132     -0.014      0.989      -0.272       0.269
end_2026_05                             0.1388      0.468      0.297      0.769      -0.818       1.095
end_2026_07                            -0.0606      0.092     -0.662      0.513      -0.248       0.127
end_2026_08                            -0.0077      0.078     -0.098      0.923      -0.168       0.153
rebuilt                                 0.4884      0.139      3.516      0.001       0.204       0.772
==============================================================================
Omnibus:                      425.609   Durbin-Watson:                   1.877
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              661.991
Skew:                           0.825   Prob(JB):                    1.78e-144
Kurtosis:                       4.253   Cond. No.                         996.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 47. ROBUST macro last values | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.276
Model:                            OLS   Adj. R-squared:                  0.272
Method:                 Least Squares   F-statistic:                     121.0
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.91e-23
Time:                        10:46:54   Log-Likelihood:                -5402.5
No. Observations:                4555   AIC:                         1.085e+04
Df Residuals:                    4533   BIC:                         1.099e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.8500      1.325      2.152      0.040       0.145       5.555
C(sector)[T.Communication Services]     0.0781      0.065      1.199      0.240      -0.055       0.211
C(sector)[T.Consumer Cyclical]         -0.0515      0.066     -0.784      0.439      -0.186       0.083
C(sector)[T.Consumer Defensive]         0.0313      0.052      0.598      0.554      -0.076       0.138
C(sector)[T.Energy]                    -0.1948      0.090     -2.160      0.039      -0.379      -0.011
C(sector)[T.Healthcare]                 0.2176      0.056      3.870      0.001       0.103       0.333
C(sector)[T.Industrials]                0.0887      0.064      1.393      0.174      -0.041       0.219
C(sector)[T.Real Estate]               -0.2653      0.091     -2.911      0.007      -0.451      -0.079
C(sector)[T.Technology]                 0.5547      0.098      5.640      0.000       0.354       0.755
C(sector)[T.Utilities]                 -0.0898      0.048     -1.887      0.069      -0.187       0.007
size                                   -0.1621      0.055     -2.933      0.006      -0.275      -0.049
leverage                               -0.2133      0.103     -2.074      0.047      -0.423      -0.003
roa                                    -6.2275      1.020     -6.107      0.000      -8.310      -4.145
growth                                  0.4114      0.057      7.246      0.000       0.295       0.527
corruption_last                        -0.3081      0.099     -3.119      0.004      -0.510      -0.106
growth_last                             0.0884      0.036      2.461      0.020       0.015       0.162
inflation_last                         -0.0204      0.006     -3.633      0.001      -0.032      -0.009
ln_gdppc_last                           0.4033      0.064      6.272      0.000       0.272       0.535
end_2026_05                            -0.0300      0.260     -0.115      0.909      -0.561       0.501
end_2026_07                             0.0849      0.062      1.377      0.179      -0.041       0.211
end_2026_08                            -0.0718      0.095     -0.756      0.456      -0.266       0.122
rebuilt                                 0.2588      0.098      2.631      0.013       0.058       0.460
==============================================================================
Omnibus:                      499.588   Durbin-Watson:                   1.888
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              777.956
Skew:                           0.795   Prob(JB):                    1.17e-169
Kurtosis:                       4.254   Cond. No.                         614.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 48. ROBUST developed markets only | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.245
Model:                            OLS   Adj. R-squared:                  0.238
Method:                 Least Squares   F-statistic:                 4.870e+12
Date:                Fri, 11 Dec 2026   Prob (F-statistic):          1.58e-110
Time:                        10:46:54   Log-Likelihood:                -2518.2
No. Observations:                2355   AIC:                             5080.
Df Residuals:                    2333   BIC:                             5207.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.3899      2.247     -0.174      0.864      -5.110       4.331
C(sector)[T.Communication Services]     0.1918      0.098      1.964      0.065      -0.013       0.397
C(sector)[T.Consumer Cyclical]          0.1514      0.072      2.110      0.049       0.001       0.302
C(sector)[T.Consumer Defensive]         0.1463      0.077      1.890      0.075      -0.016       0.309
C(sector)[T.Energy]                    -0.1596      0.129     -1.237      0.232      -0.431       0.111
C(sector)[T.Healthcare]                 0.3581      0.039      9.295      0.000       0.277       0.439
C(sector)[T.Industrials]                0.1685      0.089      1.899      0.074      -0.018       0.355
C(sector)[T.Real Estate]               -0.0972      0.130     -0.748      0.464      -0.370       0.176
C(sector)[T.Technology]                 0.4593      0.050      9.152      0.000       0.354       0.565
C(sector)[T.Utilities]                 -0.0326      0.108     -0.302      0.766      -0.259       0.194
size                                   -0.0896      0.012     -7.517      0.000      -0.115      -0.065
leverage                               -0.3384      0.116     -2.923      0.009      -0.582      -0.095
roa                                    -5.1201      0.504    -10.154      0.000      -6.179      -4.061
growth                                  0.4754      0.120      3.967      0.001       0.224       0.727
corruption_avg5                        -0.0514      0.096     -0.536      0.598      -0.253       0.150
growth_avg5                             0.0216      0.041      0.523      0.607      -0.065       0.108
inflation_avg5                          0.0981      0.068      1.433      0.169      -0.046       0.242
ln_gdppc_avg5                           0.4844      0.227      2.133      0.047       0.007       0.962
end_2026_05                             0.0970      0.319      0.304      0.765      -0.574       0.768
end_2026_07                             0.0254      0.038      0.672      0.510      -0.054       0.105
end_2026_08                            -0.0549      0.112     -0.491      0.630      -0.290       0.180
rebuilt                                 0.1484      0.057      2.584      0.019       0.028       0.269
==============================================================================
Omnibus:                      373.232   Durbin-Watson:                   1.858
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              815.691
Skew:                           0.920   Prob(JB):                    7.50e-178
Kurtosis:                       5.220   Cond. No.                     1.26e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.26e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 49. ROBUST emerging markets only | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.385
Model:                            OLS   Adj. R-squared:                  0.379
Method:                 Least Squares   F-statistic:                 6.761e+13
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           2.07e-74
Time:                        10:46:55   Log-Likelihood:                -2671.6
No. Observations:                2200   AIC:                             5387.
Df Residuals:                    2178   BIC:                             5512.
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               6.7120      1.956      3.432      0.006       2.408      11.016
C(sector)[T.Communication Services]     0.0435      0.054      0.805      0.438      -0.075       0.163
C(sector)[T.Consumer Cyclical]         -0.1723      0.052     -3.312      0.007      -0.287      -0.058
C(sector)[T.Consumer Defensive]         0.0289      0.071      0.408      0.691      -0.127       0.185
C(sector)[T.Energy]                    -0.1743      0.153     -1.141      0.278      -0.510       0.162
C(sector)[T.Healthcare]                 0.1008      0.028      3.554      0.005       0.038       0.163
C(sector)[T.Industrials]                0.1017      0.093      1.098      0.296      -0.102       0.306
C(sector)[T.Real Estate]               -0.2860      0.146     -1.956      0.076      -0.608       0.036
C(sector)[T.Technology]                 0.6970      0.081      8.559      0.000       0.518       0.876
C(sector)[T.Utilities]                 -0.0048      0.066     -0.073      0.943      -0.151       0.141
size                                   -0.2645      0.059     -4.503      0.001      -0.394      -0.135
leverage                               -0.2175      0.138     -1.579      0.143      -0.521       0.086
roa                                    -7.8477      1.039     -7.551      0.000     -10.135      -5.560
growth                                  0.4034      0.053      7.660      0.000       0.287       0.519
corruption_avg5                        -0.3011      0.136     -2.216      0.049      -0.600      -0.002
growth_avg5                             0.1811      0.022      8.205      0.000       0.133       0.230
inflation_avg5                         -0.0172      0.002     -7.462      0.000      -0.022      -0.012
ln_gdppc_avg5                           0.1931      0.161      1.203      0.254      -0.160       0.546
end_2026_05                            -0.3581      0.062     -5.821      0.000      -0.494      -0.223
end_2026_07                            -0.2251      0.103     -2.179      0.052      -0.452       0.002
end_2026_08                             0.3255      0.407      0.800      0.441      -0.570       1.221
rebuilt                                 0.0828      0.099      0.835      0.422      -0.136       0.301
==============================================================================
Omnibus:                      245.953   Durbin-Watson:                   1.876
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              366.296
Skew:                           0.820   Prob(JB):                     2.88e-80
Kurtosis:                       4.142   Cond. No.                     1.19e+03
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
[2] The condition number is large, 1.19e+03. This might indicate that there are
strong multicollinearity or other numerical problems.
```

## Extract 50. CHECK July-August, same firms | EV/Sales | H1 (M3)

Relates to Section 3.3, comparison with Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.257
Model:                            OLS   Adj. R-squared:                  0.255
Method:                 Least Squares   F-statistic:                     655.6
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.55e-34
Time:                        11:09:12   Log-Likelihood:                -7211.6
No. Observations:                5106   AIC:                         1.446e+04
Df Residuals:                    5087   BIC:                         1.459e+04
Df Model:                          18                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.0427      1.794     -0.024      0.981      -3.706       3.620
C(sector)[T.Communication Services]     0.3131      0.105      2.975      0.006       0.098       0.528
C(sector)[T.Consumer Cyclical]         -0.3029      0.094     -3.236      0.003      -0.494      -0.112
C(sector)[T.Consumer Defensive]        -0.2335      0.123     -1.900      0.067      -0.484       0.017
C(sector)[T.Energy]                     0.0155      0.103      0.151      0.881      -0.194       0.225
C(sector)[T.Healthcare]                 0.5634      0.086      6.525      0.000       0.387       0.740
C(sector)[T.Industrials]                0.0949      0.086      1.105      0.278      -0.080       0.270
C(sector)[T.Real Estate]                0.9009      0.143      6.295      0.000       0.609       1.193
C(sector)[T.Technology]                 0.6430      0.114      5.651      0.000       0.411       0.875
C(sector)[T.Utilities]                  0.7998      0.111      7.224      0.000       0.574       1.026
size                                   -0.1822      0.080     -2.271      0.030      -0.346      -0.018
leverage                                0.8453      0.121      7.001      0.000       0.599       1.092
roa                                     1.0638      0.303      3.510      0.001       0.445       1.683
growth                                  0.5992      0.078      7.730      0.000       0.441       0.757
corruption_avg5                        -0.1157      0.126     -0.918      0.366      -0.373       0.142
growth_avg5                             0.1883      0.041      4.644      0.000       0.105       0.271
inflation_avg5                         -0.0111      0.003     -4.342      0.000      -0.016      -0.006
ln_gdppc_avg5                           0.3576      0.096      3.715      0.001       0.161       0.554
rebuilt                                 0.3199      0.156      2.053      0.049       0.002       0.638
==============================================================================
Omnibus:                       41.894   Durbin-Watson:                   1.873
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               60.762
Skew:                           0.080   Prob(JB):                     6.39e-14
Kurtosis:                       3.510   Cond. No.                         723.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 51. CHECK later price window | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.255
Model:                            OLS   Adj. R-squared:                  0.252
Method:                 Least Squares   F-statistic:                     626.9
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.08e-33
Time:                        11:09:13   Log-Likelihood:                -7178.7
No. Observations:                5106   AIC:                         1.440e+04
Df Residuals:                    5087   BIC:                         1.452e+04
Df Model:                          18                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.0365      1.806      0.020      0.984      -3.653       3.726
C(sector)[T.Communication Services]     0.2827      0.113      2.496      0.018       0.051       0.514
C(sector)[T.Consumer Cyclical]         -0.3415      0.098     -3.471      0.002      -0.542      -0.141
C(sector)[T.Consumer Defensive]        -0.2453      0.132     -1.860      0.073      -0.515       0.024
C(sector)[T.Energy]                     0.0708      0.109      0.651      0.520      -0.151       0.293
C(sector)[T.Healthcare]                 0.5535      0.086      6.427      0.000       0.378       0.729
C(sector)[T.Industrials]                0.0625      0.093      0.673      0.506      -0.127       0.252
C(sector)[T.Real Estate]                0.8907      0.147      6.047      0.000       0.590       1.191
C(sector)[T.Technology]                 0.6208      0.110      5.641      0.000       0.396       0.846
C(sector)[T.Utilities]                  0.7966      0.117      6.784      0.000       0.557       1.036
size                                   -0.1792      0.082     -2.186      0.037      -0.346      -0.012
leverage                                0.8480      0.127      6.659      0.000       0.588       1.108
roa                                     1.0614      0.302      3.513      0.001       0.444       1.678
growth                                  0.5893      0.082      7.218      0.000       0.423       0.756
corruption_avg5                        -0.1135      0.127     -0.895      0.378      -0.372       0.145
growth_avg5                             0.1728      0.040      4.270      0.000       0.090       0.255
inflation_avg5                         -0.0134      0.003     -5.063      0.000      -0.019      -0.008
ln_gdppc_avg5                           0.3489      0.096      3.625      0.001       0.152       0.545
rebuilt                                 0.3238      0.160      2.029      0.051      -0.002       0.650
==============================================================================
Omnibus:                       35.677   Durbin-Watson:                   1.877
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               53.094
Skew:                           0.031   Prob(JB):                     2.96e-12
Kurtosis:                       3.496   Cond. No.                         723.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 52. CHECK later price window | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.257
Model:                            OLS   Adj. R-squared:                  0.254
Method:                 Least Squares   F-statistic:                     538.4
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           7.72e-33
Time:                        11:09:13   Log-Likelihood:                -7173.0
No. Observations:                5106   AIC:                         1.439e+04
Df Residuals:                    5086   BIC:                         1.452e+04
Df Model:                          19                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.6040      1.880      0.321      0.750      -3.235       4.443
C(sector)[T.Communication Services]     0.2787      0.114      2.453      0.020       0.047       0.511
C(sector)[T.Consumer Cyclical]         -0.3446      0.099     -3.488      0.002      -0.546      -0.143
C(sector)[T.Consumer Defensive]        -0.2490      0.132     -1.884      0.069      -0.519       0.021
C(sector)[T.Energy]                     0.0721      0.108      0.671      0.508      -0.148       0.292
C(sector)[T.Healthcare]                 0.5453      0.086      6.306      0.000       0.369       0.722
C(sector)[T.Industrials]                0.0606      0.093      0.650      0.521      -0.130       0.251
C(sector)[T.Real Estate]                0.8846      0.149      5.955      0.000       0.581       1.188
C(sector)[T.Technology]                 0.6167      0.111      5.556      0.000       0.390       0.843
C(sector)[T.Utilities]                  0.7975      0.118      6.764      0.000       0.557       1.038
size                                   -0.1803      0.082     -2.204      0.035      -0.347      -0.013
leverage                                0.8250      0.124      6.669      0.000       0.572       1.078
roa                                     1.0258      0.299      3.435      0.002       0.416       1.636
growth                                  0.5891      0.081      7.250      0.000       0.423       0.755
corruption_avg5                        -0.1077      0.124     -0.866      0.393      -0.362       0.146
growth_avg5                             0.1939      0.044      4.421      0.000       0.104       0.283
inflation_avg5                         -0.0145      0.003     -5.510      0.000      -0.020      -0.009
ln_gdppc_avg5                           0.3207      0.095      3.363      0.002       0.126       0.515
disclosure_last                        -0.0383      0.014     -2.744      0.010      -0.067      -0.010
rebuilt                                 0.3274      0.160      2.041      0.050      -0.000       0.655
==============================================================================
Omnibus:                       37.263   Durbin-Watson:                   1.876
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               55.465
Skew:                           0.042   Prob(JB):                     9.04e-13
Kurtosis:                       3.504   Cond. No.                         827.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 53. CHECK later price window | EV/Sales | H2b (M5)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.317
Model:                            OLS   Adj. R-squared:                  0.309
Method:                 Least Squares   F-statistic:                     339.2
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           2.08e-29
Time:                        11:09:14   Log-Likelihood:                -4893.9
No. Observations:                3724   AIC:                             9882.
Df Residuals:                    3677   BIC:                         1.017e+04
Df Model:                          46                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.7708      1.106      4.314      0.000       2.512       7.029
C(sector)[T.Communication Services]     0.0747      0.108      0.694      0.493      -0.145       0.295
C(sector)[T.Consumer Cyclical]         -0.5678      0.091     -6.209      0.000      -0.755      -0.381
C(sector)[T.Consumer Defensive]        -0.3958      0.109     -3.621      0.001      -0.619      -0.173
C(sector)[T.Energy]                    -0.1507      0.074     -2.042      0.050      -0.301     3.5e-05
C(sector)[T.Healthcare]                 0.2962      0.071      4.183      0.000       0.152       0.441
C(sector)[T.Industrials]               -0.0624      0.079     -0.786      0.438      -0.225       0.100
C(sector)[T.Real Estate]                0.5962      0.176      3.396      0.002       0.238       0.955
C(sector)[T.Technology]                 0.4583      0.083      5.489      0.000       0.288       0.629
C(sector)[T.Utilities]                  0.7545      0.114      6.628      0.000       0.522       0.987
C(iso3)[T.BRA]                         -0.1259      0.056     -2.263      0.031      -0.240      -0.012
C(iso3)[T.CAN]                          0.4051      0.071      5.699      0.000       0.260       0.550
C(iso3)[T.CHE]                          0.5535      0.072      7.738      0.000       0.407       0.700
C(iso3)[T.CHN]                          0.3511      0.030     11.586      0.000       0.289       0.413
C(iso3)[T.DEU]                         -0.2247      0.074     -3.050      0.005      -0.375      -0.074
C(iso3)[T.DNK]                          0.1528      0.040      3.821      0.001       0.071       0.234
C(iso3)[T.ESP]                         -0.2261      0.083     -2.732      0.010      -0.395      -0.057
C(iso3)[T.FIN]                          0.0109      0.044      0.248      0.806      -0.079       0.100
C(iso3)[T.FRA]                          0.0066      0.103      0.064      0.949      -0.204       0.217
C(iso3)[T.GBR]                          0.1195      0.076      1.574      0.126      -0.036       0.275
C(iso3)[T.GRC]                          0.0051      0.039      0.132      0.896      -0.074       0.084
C(iso3)[T.HKG]                          0.1360      0.089      1.535      0.135      -0.045       0.317
C(iso3)[T.IDN]                         -0.4096      0.034    -12.167      0.000      -0.478      -0.341
C(iso3)[T.IND]                          0.4711      0.062      7.555      0.000       0.344       0.598
C(iso3)[T.IRL]                          0.3320      0.120      2.758      0.010       0.086       0.578
C(iso3)[T.ISR]                          0.6424      0.042     15.304      0.000       0.557       0.728
C(iso3)[T.ITA]                          0.0111      0.073      0.151      0.881      -0.139       0.161
C(iso3)[T.JPN]                         -0.0170      0.028     -0.603      0.551      -0.075       0.041
C(iso3)[T.KOR]                         -0.4513      0.029    -15.775      0.000      -0.510      -0.393
C(iso3)[T.MEX]                          0.2432      0.072      3.390      0.002       0.097       0.390
C(iso3)[T.MYS]                         -0.0131      0.018     -0.719      0.478      -0.050       0.024
C(iso3)[T.NLD]                          0.3053      0.092      3.335      0.002       0.118       0.492
C(iso3)[T.NOR]                          0.2845      0.032      8.998      0.000       0.220       0.349
C(iso3)[T.SAU]                          0.2701      0.033      8.306      0.000       0.204       0.337
C(iso3)[T.SGP]                          0.1465      0.044      3.322      0.002       0.056       0.237
C(iso3)[T.SWE]                          0.3292      0.046      7.147      0.000       0.235       0.423
C(iso3)[T.THA]                         -0.2379      0.040     -6.010      0.000      -0.319      -0.157
C(iso3)[T.TUR]                         -0.3010      0.020    -14.919      0.000      -0.342      -0.260
C(iso3)[T.USA]                          0.3500      0.072      4.893      0.000       0.204       0.496
C(iso3)[T.ZAF]                         -0.2471      0.044     -5.602      0.000      -0.337      -0.157
size                                   -0.2406      0.045     -5.379      0.000      -0.332      -0.149
leverage                                0.7277      0.130      5.579      0.000       0.461       0.994
roa                                     1.0920      0.302      3.620      0.001       0.476       1.708
growth                                  0.6705      0.052     12.840      0.000       0.564       0.777
ln_analysts                             0.3653      0.092      3.957      0.000       0.177       0.554
ln_dispersion                          -0.0307      0.045     -0.685      0.499      -0.122       0.061
rebuilt                                 0.1757      0.073      2.409      0.022       0.027       0.325
==============================================================================
Omnibus:                       79.104   Durbin-Watson:                   1.909
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              159.408
Skew:                           0.099   Prob(JB):                     2.43e-35
Kurtosis:                       3.994   Cond. No.                         688.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 54. CHECK later price window | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.247
Model:                            OLS   Adj. R-squared:                  0.245
Method:                 Least Squares   F-statistic:                     106.0
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.08e-22
Time:                        11:09:15   Log-Likelihood:                -5585.0
No. Observations:                4742   AIC:                         1.121e+04
Df Residuals:                    4723   BIC:                         1.133e+04
Df Model:                          18                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.1665      1.888      1.147      0.260      -1.689       6.022
C(sector)[T.Communication Services]    -0.0623      0.108     -0.575      0.569      -0.283       0.159
C(sector)[T.Consumer Cyclical]         -0.1317      0.074     -1.785      0.084      -0.282       0.019
C(sector)[T.Consumer Defensive]         0.0361      0.060      0.598      0.554      -0.087       0.159
C(sector)[T.Energy]                    -0.2955      0.072     -4.080      0.000      -0.443      -0.148
C(sector)[T.Healthcare]                 0.3274      0.066      4.976      0.000       0.193       0.462
C(sector)[T.Industrials]                0.1527      0.036      4.268      0.000       0.080       0.226
C(sector)[T.Real Estate]                0.2372      0.078      3.046      0.005       0.078       0.396
C(sector)[T.Technology]                 0.6685      0.119      5.627      0.000       0.426       0.911
C(sector)[T.Utilities]                  0.0767      0.062      1.240      0.224      -0.050       0.203
size                                   -0.1458      0.067     -2.166      0.038      -0.283      -0.008
leverage                                0.4000      0.150      2.669      0.012       0.094       0.706
roa                                    -3.0591      1.059     -2.889      0.007      -5.221      -0.897
growth                                  0.3651      0.051      7.150      0.000       0.261       0.469
corruption_avg5                        -0.1235      0.137     -0.903      0.374      -0.403       0.156
growth_avg5                             0.1361      0.031      4.344      0.000       0.072       0.200
inflation_avg5                         -0.0186      0.003     -6.482      0.000      -0.025      -0.013
ln_gdppc_avg5                           0.2971      0.131      2.273      0.030       0.030       0.564
rebuilt                                 0.3431      0.155      2.214      0.035       0.027       0.660
==============================================================================
Omnibus:                      322.449   Durbin-Watson:                   1.871
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              580.435
Skew:                           0.501   Prob(JB):                    9.13e-127
Kurtosis:                       4.391   Cond. No.                         722.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 55. CHECK later price window | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.278
Model:                            OLS   Adj. R-squared:                  0.275
Method:                 Least Squares   F-statistic:                     191.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.18e-26
Time:                        11:09:17   Log-Likelihood:                -5065.3
No. Observations:                4289   AIC:                         1.017e+04
Df Residuals:                    4270   BIC:                         1.029e+04
Df Model:                          18                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.2698      1.663      1.966      0.059      -0.127       6.667
C(sector)[T.Communication Services]     0.0521      0.061      0.852      0.401      -0.073       0.177
C(sector)[T.Consumer Cyclical]         -0.0748      0.060     -1.248      0.222      -0.197       0.048
C(sector)[T.Consumer Defensive]         0.0438      0.058      0.759      0.454      -0.074       0.162
C(sector)[T.Energy]                    -0.1262      0.085     -1.480      0.149      -0.300       0.048
C(sector)[T.Healthcare]                 0.2290      0.056      4.056      0.000       0.114       0.344
C(sector)[T.Industrials]                0.0809      0.057      1.419      0.166      -0.036       0.197
C(sector)[T.Real Estate]               -0.2654      0.093     -2.861      0.008      -0.455      -0.076
C(sector)[T.Technology]                 0.5604      0.093      6.053      0.000       0.371       0.749
C(sector)[T.Utilities]                 -0.0696      0.050     -1.401      0.171      -0.171       0.032
size                                   -0.1571      0.059     -2.653      0.013      -0.278      -0.036
leverage                               -0.1862      0.094     -1.985      0.056      -0.378       0.005
roa                                    -6.1911      1.128     -5.489      0.000      -8.495      -3.887
growth                                  0.3743      0.051      7.288      0.000       0.269       0.479
corruption_avg5                        -0.0916      0.142     -0.643      0.525      -0.382       0.199
growth_avg5                             0.1556      0.036      4.308      0.000       0.082       0.229
inflation_avg5                         -0.0140      0.003     -5.123      0.000      -0.020      -0.008
ln_gdppc_avg5                           0.3053      0.119      2.563      0.016       0.062       0.549
rebuilt                                 0.3545      0.147      2.413      0.022       0.054       0.655
==============================================================================
Omnibus:                      452.551   Durbin-Watson:                   1.877
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              704.155
Skew:                           0.770   Prob(JB):                    1.24e-153
Kurtosis:                       4.253   Cond. No.                         717.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 56. CHECK latest balance sheet | EV/Sales | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.265
Model:                            OLS   Adj. R-squared:                  0.262
Method:                 Least Squares   F-statistic:                     1255.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.00e-39
Time:                        11:09:19   Log-Likelihood:                -8471.9
No. Observations:                6063   AIC:                         1.699e+04
Df Residuals:                    6041   BIC:                         1.714e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.2301      1.670      0.138      0.891      -3.175       3.635
C(sector)[T.Communication Services]     0.3033      0.093      3.273      0.003       0.114       0.492
C(sector)[T.Consumer Cyclical]         -0.2786      0.086     -3.241      0.003      -0.454      -0.103
C(sector)[T.Consumer Defensive]        -0.2192      0.105     -2.089      0.045      -0.433      -0.005
C(sector)[T.Energy]                  6.011e-05      0.106      0.001      1.000      -0.215       0.216
C(sector)[T.Healthcare]                 0.5842      0.072      8.098      0.000       0.437       0.731
C(sector)[T.Industrials]                0.0976      0.074      1.318      0.197      -0.053       0.249
C(sector)[T.Real Estate]                0.9316      0.137      6.776      0.000       0.651       1.212
C(sector)[T.Technology]                 0.6171      0.112      5.499      0.000       0.388       0.846
C(sector)[T.Utilities]                  0.7675      0.115      6.662      0.000       0.533       1.003
size                                   -0.1706      0.074     -2.314      0.027      -0.321      -0.020
leverage                                0.8337      0.152      5.478      0.000       0.523       1.144
roa                                     1.4453      0.395      3.663      0.001       0.641       2.250
growth                                  0.6072      0.076      8.023      0.000       0.453       0.762
corruption_avg5                        -0.0311      0.090     -0.346      0.732      -0.214       0.152
growth_avg5                             0.2133      0.037      5.766      0.000       0.138       0.289
inflation_avg5                         -0.0092      0.003     -2.965      0.006      -0.015      -0.003
ln_gdppc_avg5                           0.2896      0.078      3.705      0.001       0.130       0.449
end_2026_05                            -0.0991      0.166     -0.596      0.556      -0.439       0.240
end_2026_07                             0.0774      0.143      0.540      0.593      -0.215       0.370
end_2026_08                            -0.3249      0.065     -5.012      0.000      -0.457      -0.193
rebuilt                                 0.3000      0.127      2.371      0.024       0.042       0.558
==============================================================================
Omnibus:                       61.781   Durbin-Watson:                   1.859
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               99.787
Skew:                           0.057   Prob(JB):                     2.15e-22
Kurtosis:                       3.618   Cond. No.                         602.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 57. CHECK latest balance sheet | EV/Sales | H2a (M4)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.268
Model:                            OLS   Adj. R-squared:                  0.265
Method:                 Least Squares   F-statistic:                     973.8
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.91e-38
Time:                        11:09:20   Log-Likelihood:                -8459.1
No. Observations:                6063   AIC:                         1.696e+04
Df Residuals:                    6040   BIC:                         1.712e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.4475      1.544      0.290      0.774      -2.702       3.596
C(sector)[T.Communication Services]     0.2975      0.092      3.240      0.003       0.110       0.485
C(sector)[T.Consumer Cyclical]         -0.2887      0.086     -3.365      0.002      -0.464      -0.114
C(sector)[T.Consumer Defensive]        -0.2256      0.105     -2.159      0.039      -0.439      -0.012
C(sector)[T.Energy]                     0.0002      0.103      0.002      0.999      -0.211       0.211
C(sector)[T.Healthcare]                 0.5688      0.073      7.738      0.000       0.419       0.719
C(sector)[T.Industrials]                0.0911      0.074      1.223      0.230      -0.061       0.243
C(sector)[T.Real Estate]                0.9277      0.139      6.663      0.000       0.644       1.212
C(sector)[T.Technology]                 0.6102      0.114      5.370      0.000       0.378       0.842
C(sector)[T.Utilities]                  0.7643      0.115      6.633      0.000       0.529       0.999
size                                   -0.1716      0.073     -2.341      0.026      -0.321      -0.022
leverage                                0.7877      0.153      5.155      0.000       0.476       1.099
roa                                     1.3605      0.392      3.467      0.002       0.560       2.161
growth                                  0.6024      0.074      8.138      0.000       0.451       0.753
corruption_avg5                        -0.0888      0.087     -1.015      0.318      -0.267       0.090
growth_avg5                             0.2253      0.036      6.199      0.000       0.151       0.299
inflation_avg5                         -0.0115      0.003     -4.415      0.000      -0.017      -0.006
ln_gdppc_avg5                           0.3115      0.071      4.406      0.000       0.167       0.456
disclosure_last                        -0.0474      0.013     -3.608      0.001      -0.074      -0.021
end_2026_05                            -0.0917      0.182     -0.504      0.617      -0.462       0.279
end_2026_07                             0.0713      0.138      0.516      0.609      -0.210       0.353
end_2026_08                            -0.3261      0.063     -5.202      0.000      -0.454      -0.198
rebuilt                                 0.2728      0.118      2.306      0.028       0.032       0.514
==============================================================================
Omnibus:                       65.805   Durbin-Watson:                   1.867
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              106.521
Skew:                           0.070   Prob(JB):                     7.40e-24
Kurtosis:                       3.634   Cond. No.                         640.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 58. CHECK latest balance sheet | EV/Sales | H2b (M5)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.327
Model:                            OLS   Adj. R-squared:                  0.320
Method:                 Least Squares   F-statistic:                     454.0
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.19e-32
Time:                        11:09:20   Log-Likelihood:                -5893.2
No. Observations:                4533   AIC:                         1.189e+04
Df Residuals:                    4482   BIC:                         1.222e+04
Df Model:                          50                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.7076      0.955      4.927      0.000       2.759       6.656
C(sector)[T.Communication Services]     0.1411      0.093      1.511      0.141      -0.049       0.332
C(sector)[T.Consumer Cyclical]         -0.4873      0.095     -5.141      0.000      -0.681      -0.294
C(sector)[T.Consumer Defensive]        -0.3441      0.088     -3.899      0.000      -0.524      -0.164
C(sector)[T.Energy]                    -0.1884      0.070     -2.679      0.012      -0.332      -0.045
C(sector)[T.Healthcare]                 0.3285      0.078      4.194      0.000       0.169       0.488
C(sector)[T.Industrials]                0.0005      0.073      0.006      0.995      -0.148       0.149
C(sector)[T.Real Estate]                0.6886      0.194      3.541      0.001       0.292       1.085
C(sector)[T.Technology]                 0.4299      0.083      5.152      0.000       0.260       0.600
C(sector)[T.Utilities]                  0.7569      0.105      7.201      0.000       0.543       0.971
C(iso3)[T.BEL]                          0.0073      0.045      0.164      0.871      -0.084       0.099
C(iso3)[T.BRA]                         -0.2305      0.057     -4.049      0.000      -0.347      -0.114
C(iso3)[T.CAN]                          0.3297      0.066      4.985      0.000       0.195       0.465
C(iso3)[T.CHE]                          0.5013      0.070      7.123      0.000       0.358       0.645
C(iso3)[T.CHN]                          0.3348      0.035      9.604      0.000       0.264       0.406
C(iso3)[T.DEU]                         -0.2647      0.074     -3.594      0.001      -0.415      -0.114
C(iso3)[T.DNK]                          0.0935      0.047      1.973      0.057      -0.003       0.190
C(iso3)[T.ESP]                         -0.2572      0.076     -3.362      0.002      -0.413      -0.101
C(iso3)[T.FIN]                         -0.0906      0.048     -1.886      0.069      -0.189       0.007
C(iso3)[T.FRA]                         -0.0572      0.093     -0.614      0.543      -0.247       0.133
C(iso3)[T.GBR]                         -0.0340      0.072     -0.472      0.640      -0.181       0.113
C(iso3)[T.GRC]                         -0.0932      0.039     -2.420      0.022      -0.172      -0.015
C(iso3)[T.HKG]                          0.0527      0.096      0.548      0.588      -0.143       0.249
C(iso3)[T.IDN]                         -0.4859      0.039    -12.508      0.000      -0.565      -0.407
C(iso3)[T.IND]                          0.2815      0.023     12.453      0.000       0.235       0.328
C(iso3)[T.IRL]                          0.3930      0.113      3.482      0.002       0.163       0.623
C(iso3)[T.ISR]                          0.6359      0.039     16.107      0.000       0.555       0.716
C(iso3)[T.ITA]                         -0.0803      0.069     -1.158      0.256      -0.222       0.061
C(iso3)[T.JPN]                         -0.1080      0.036     -2.999      0.005      -0.181      -0.035
C(iso3)[T.KOR]                         -0.5129      0.029    -17.875      0.000      -0.571      -0.454
C(iso3)[T.MEX]                          0.1864      0.074      2.511      0.017       0.035       0.338
C(iso3)[T.MYS]                         -0.0988      0.026     -3.737      0.001      -0.153      -0.045
C(iso3)[T.NLD]                          0.2324      0.081      2.873      0.007       0.067       0.397
C(iso3)[T.NOR]                          0.1270      0.037      3.425      0.002       0.051       0.203
C(iso3)[T.SAU]                          0.2510      0.040      6.247      0.000       0.169       0.333
C(iso3)[T.SGP]                          0.1054      0.043      2.424      0.021       0.017       0.194
C(iso3)[T.SWE]                          0.2583      0.048      5.345      0.000       0.160       0.357
C(iso3)[T.THA]                         -0.3227      0.043     -7.463      0.000      -0.411      -0.234
C(iso3)[T.TUR]                         -0.3377      0.027    -12.425      0.000      -0.393      -0.282
C(iso3)[T.USA]                          0.3374      0.071      4.743      0.000       0.192       0.482
C(iso3)[T.ZAF]                         -0.3621      0.053     -6.867      0.000      -0.470      -0.255
size                                   -0.2346      0.040     -5.919      0.000      -0.315      -0.154
leverage                                0.6507      0.151      4.308      0.000       0.343       0.959
roa                                     1.2728      0.353      3.610      0.001       0.554       1.992
growth                                  0.6806      0.052     12.987      0.000       0.574       0.787
ln_analysts                             0.3572      0.085      4.179      0.000       0.183       0.531
ln_dispersion                          -0.0218      0.044     -0.499      0.622      -0.111       0.067
end_2026_05                            -0.1484      0.227     -0.653      0.519      -0.612       0.315
end_2026_07                            -0.0506      0.090     -0.563      0.578      -0.234       0.133
end_2026_08                            -0.2462      0.033     -7.503      0.000      -0.313      -0.179
rebuilt                                 0.1172      0.056      2.090      0.045       0.003       0.232
==============================================================================
Omnibus:                      115.153   Durbin-Watson:                   1.914
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              250.669
Skew:                           0.114   Prob(JB):                     3.70e-55
Kurtosis:                       4.129   Cond. No.                         702.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 59. CHECK latest balance sheet, without India | EV/Sales | H1 (M3)

Relates to Section 3.3.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.266
Model:                            OLS   Adj. R-squared:                  0.263
Method:                 Least Squares   F-statistic:                     932.3
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.21e-36
Time:                        11:09:20   Log-Likelihood:                -7852.4
No. Observations:                5595   AIC:                         1.575e+04
Df Residuals:                    5573   BIC:                         1.589e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.7440      1.636     -0.455      0.653      -4.085       2.597
C(sector)[T.Communication Services]     0.2702      0.098      2.747      0.010       0.069       0.471
C(sector)[T.Consumer Cyclical]         -0.3361      0.096     -3.510      0.001      -0.532      -0.141
C(sector)[T.Consumer Defensive]        -0.2565      0.121     -2.125      0.042      -0.503      -0.010
C(sector)[T.Energy]                    -0.0138      0.112     -0.124      0.902      -0.242       0.214
C(sector)[T.Healthcare]                 0.5411      0.084      6.453      0.000       0.370       0.712
C(sector)[T.Industrials]                0.0701      0.087      0.801      0.429      -0.109       0.249
C(sector)[T.Real Estate]                0.8958      0.136      6.591      0.000       0.618       1.173
C(sector)[T.Technology]                 0.6273      0.112      5.597      0.000       0.398       0.856
C(sector)[T.Utilities]                  0.7787      0.118      6.615      0.000       0.538       1.019
size                                   -0.1706      0.078     -2.191      0.036      -0.330      -0.012
leverage                                0.8014      0.154      5.193      0.000       0.486       1.117
roa                                     1.2076      0.354      3.411      0.002       0.485       1.931
growth                                  0.6034      0.075      8.024      0.000       0.450       0.757
corruption_avg5                        -0.1729      0.118     -1.463      0.154      -0.414       0.068
growth_avg5                             0.1806      0.041      4.399      0.000       0.097       0.264
inflation_avg5                         -0.0115      0.003     -4.386      0.000      -0.017      -0.006
ln_gdppc_avg5                           0.4104      0.082      4.984      0.000       0.242       0.579
end_2026_05                            -0.1040      0.184     -0.565      0.576      -0.480       0.272
end_2026_07                             0.0513      0.136      0.377      0.709      -0.227       0.329
end_2026_08                            -0.3261      0.065     -4.980      0.000      -0.460      -0.192
rebuilt                                 0.2614      0.143      1.827      0.078      -0.031       0.554
==============================================================================
Omnibus:                       54.494   Durbin-Watson:                   1.891
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               82.776
Skew:                           0.085   Prob(JB):                     1.06e-18
Kurtosis:                       3.571   Cond. No.                         712.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 60. CHECK latest balance sheet, without India | EV/Sales | H2a (M4)

Relates to Section 3.3.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.267
Model:                            OLS   Adj. R-squared:                  0.264
Method:                 Least Squares   F-statistic:                     1647.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.89e-40
Time:                        11:09:21   Log-Likelihood:                -7848.5
No. Observations:                5595   AIC:                         1.574e+04
Df Residuals:                    5572   BIC:                         1.590e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.2203      1.732     -0.127      0.900      -3.757       3.317
C(sector)[T.Communication Services]     0.2704      0.098      2.750      0.010       0.070       0.471
C(sector)[T.Consumer Cyclical]         -0.3367      0.096     -3.515      0.001      -0.532      -0.141
C(sector)[T.Consumer Defensive]        -0.2583      0.121     -2.138      0.041      -0.505      -0.012
C(sector)[T.Energy]                    -0.0112      0.111     -0.101      0.921      -0.238       0.215
C(sector)[T.Healthcare]                 0.5365      0.084      6.411      0.000       0.366       0.707
C(sector)[T.Industrials]                0.0695      0.088      0.791      0.435      -0.110       0.249
C(sector)[T.Real Estate]                0.8905      0.137      6.502      0.000       0.611       1.170
C(sector)[T.Technology]                 0.6254      0.113      5.558      0.000       0.396       0.855
C(sector)[T.Utilities]                  0.7804      0.118      6.605      0.000       0.539       1.022
size                                   -0.1713      0.078     -2.200      0.036      -0.330      -0.012
leverage                                0.7873      0.152      5.165      0.000       0.476       1.099
roa                                     1.1924      0.354      3.367      0.002       0.469       1.916
growth                                  0.6035      0.075      8.032      0.000       0.450       0.757
corruption_avg5                        -0.1577      0.121     -1.306      0.201      -0.404       0.089
growth_avg5                             0.2000      0.046      4.368      0.000       0.106       0.293
inflation_avg5                         -0.0122      0.003     -4.615      0.000      -0.018      -0.007
ln_gdppc_avg5                           0.3792      0.086      4.389      0.000       0.203       0.556
disclosure_last                        -0.0314      0.015     -2.081      0.046      -0.062      -0.001
end_2026_05                            -0.0930      0.191     -0.487      0.630      -0.483       0.297
end_2026_07                             0.0589      0.134      0.439      0.664      -0.215       0.333
end_2026_08                            -0.3232      0.064     -5.017      0.000      -0.455      -0.192
rebuilt                                 0.2672      0.146      1.834      0.077      -0.030       0.565
==============================================================================
Omnibus:                       56.856   Durbin-Watson:                   1.888
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               86.331
Skew:                           0.092   Prob(JB):                     1.79e-19
Kurtosis:                       3.580   Cond. No.                         840.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 61. CHECK latest balance sheet | EV/EBITDA | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.245
Model:                            OLS   Adj. R-squared:                  0.243
Method:                 Least Squares   F-statistic:                     208.7
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.04e-27
Time:                        11:09:21   Log-Likelihood:                -6575.7
No. Observations:                5663   AIC:                         1.320e+04
Df Residuals:                    5641   BIC:                         1.334e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.5979      1.594      1.630      0.113      -0.653       5.848
C(sector)[T.Communication Services]    -0.0349      0.086     -0.408      0.686      -0.210       0.140
C(sector)[T.Consumer Cyclical]         -0.0405      0.079     -0.510      0.614      -0.203       0.122
C(sector)[T.Consumer Defensive]         0.0876      0.050      1.754      0.089      -0.014       0.189
C(sector)[T.Energy]                    -0.3283      0.073     -4.479      0.000      -0.478      -0.179
C(sector)[T.Healthcare]                 0.3631      0.074      4.935      0.000       0.213       0.513
C(sector)[T.Industrials]                0.1999      0.046      4.300      0.000       0.105       0.295
C(sector)[T.Real Estate]                0.2650      0.082      3.227      0.003       0.098       0.432
C(sector)[T.Technology]                 0.6615      0.121      5.479      0.000       0.415       0.908
C(sector)[T.Utilities]                  0.0626      0.069      0.914      0.368      -0.077       0.202
size                                   -0.1382      0.059     -2.352      0.025      -0.258      -0.018
leverage                                0.3767      0.148      2.542      0.016       0.074       0.679
roa                                    -2.5632      0.891     -2.877      0.007      -4.380      -0.746
growth                                  0.3808      0.052      7.293      0.000       0.274       0.487
corruption_avg5                        -0.0216      0.095     -0.228      0.821      -0.215       0.171
growth_avg5                             0.1772      0.029      6.168      0.000       0.119       0.236
inflation_avg5                         -0.0144      0.002     -6.684      0.000      -0.019      -0.010
ln_gdppc_avg5                           0.2130      0.104      2.049      0.049       0.001       0.425
end_2026_05                            -0.0430      0.095     -0.453      0.653      -0.236       0.150
end_2026_07                             0.2205      0.081      2.709      0.011       0.055       0.387
end_2026_08                             0.0013      0.052      0.026      0.979      -0.104       0.107
rebuilt                                 0.3440      0.112      3.072      0.004       0.116       0.572
==============================================================================
Omnibus:                      342.991   Durbin-Watson:                   1.846
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              566.766
Skew:                           0.483   Prob(JB):                    8.48e-124
Kurtosis:                       4.212   Cond. No.                         605.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 62. CHECK latest balance sheet | EV/EBITDA | H2a (M4)

Relates to Section 3.3.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.248
Model:                            OLS   Adj. R-squared:                  0.245
Method:                 Least Squares   F-statistic:                     333.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           6.08e-31
Time:                        11:09:21   Log-Likelihood:                -6566.3
No. Observations:                5663   AIC:                         1.318e+04
Df Residuals:                    5640   BIC:                         1.333e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.7488      1.462      1.880      0.070      -0.233       5.731
C(sector)[T.Communication Services]    -0.0390      0.085     -0.461      0.648      -0.211       0.133
C(sector)[T.Consumer Cyclical]         -0.0472      0.078     -0.605      0.549      -0.206       0.112
C(sector)[T.Consumer Defensive]         0.0835      0.049      1.713      0.097      -0.016       0.183
C(sector)[T.Energy]                    -0.3273      0.073     -4.488      0.000      -0.476      -0.179
C(sector)[T.Healthcare]                 0.3541      0.072      4.948      0.000       0.208       0.500
C(sector)[T.Industrials]                0.1951      0.045      4.375      0.000       0.104       0.286
C(sector)[T.Real Estate]                0.2597      0.089      2.921      0.006       0.078       0.441
C(sector)[T.Technology]                 0.6568      0.122      5.397      0.000       0.409       0.905
C(sector)[T.Utilities]                  0.0606      0.068      0.889      0.381      -0.078       0.200
size                                   -0.1392      0.058     -2.382      0.024      -0.258      -0.020
leverage                                0.3424      0.153      2.236      0.033       0.030       0.655
roa                                    -2.6522      0.897     -2.956      0.006      -4.482      -0.822
growth                                  0.3797      0.052      7.348      0.000       0.274       0.485
corruption_avg5                        -0.0614      0.103     -0.593      0.557      -0.272       0.150
growth_avg5                             0.1857      0.029      6.301      0.000       0.126       0.246
inflation_avg5                         -0.0160      0.002     -6.554      0.000      -0.021      -0.011
ln_gdppc_avg5                           0.2291      0.099      2.313      0.028       0.027       0.431
disclosure_last                        -0.0329      0.018     -1.797      0.082      -0.070       0.004
end_2026_05                            -0.0345      0.100     -0.344      0.733      -0.239       0.170
end_2026_07                             0.2186      0.078      2.800      0.009       0.059       0.378
end_2026_08                             0.0006      0.052      0.012      0.990      -0.104       0.106
rebuilt                                 0.3260      0.109      2.988      0.005       0.103       0.549
==============================================================================
Omnibus:                      355.823   Durbin-Watson:                   1.852
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              591.924
Skew:                           0.495   Prob(JB):                    2.92e-129
Kurtosis:                       4.237   Cond. No.                         644.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 63. CHECK latest balance sheet | P/E | H1 (M3)

Relates to Appendix 4.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.278
Model:                            OLS   Adj. R-squared:                  0.275
Method:                 Least Squares   F-statistic:                     493.6
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.84e-33
Time:                        11:09:22   Log-Likelihood:                -6054.5
No. Observations:                5167   AIC:                         1.215e+04
Df Residuals:                    5145   BIC:                         1.230e+04
Df Model:                          21                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.7700      1.437      2.623      0.013       0.839       6.701
C(sector)[T.Communication Services]     0.0773      0.057      1.350      0.187      -0.040       0.194
C(sector)[T.Consumer Cyclical]          0.0023      0.073      0.032      0.975      -0.146       0.150
C(sector)[T.Consumer Defensive]         0.0667      0.053      1.259      0.217      -0.041       0.175
C(sector)[T.Energy]                    -0.2148      0.087     -2.480      0.019      -0.391      -0.038
C(sector)[T.Healthcare]                 0.2582      0.061      4.218      0.000       0.133       0.383
C(sector)[T.Industrials]                0.1143      0.062      1.838      0.076      -0.013       0.241
C(sector)[T.Real Estate]               -0.2231      0.090     -2.482      0.019      -0.406      -0.040
C(sector)[T.Technology]                 0.5463      0.096      5.678      0.000       0.350       0.743
C(sector)[T.Utilities]                 -0.0803      0.042     -1.923      0.064      -0.165       0.005
size                                   -0.1535      0.052     -2.967      0.006      -0.259      -0.048
leverage                               -0.1339      0.091     -1.466      0.153      -0.320       0.052
roa                                    -5.8074      0.937     -6.199      0.000      -7.718      -3.897
growth                                  0.3940      0.051      7.731      0.000       0.290       0.498
corruption_avg5                         0.0117      0.096      0.121      0.905      -0.185       0.208
growth_avg5                             0.1940      0.032      6.122      0.000       0.129       0.259
inflation_avg5                         -0.0092      0.003     -2.915      0.007      -0.016      -0.003
ln_gdppc_avg5                           0.2239      0.088      2.534      0.017       0.044       0.404
end_2026_05                             0.0495      0.209      0.237      0.814      -0.377       0.476
end_2026_07                             0.1121      0.072      1.559      0.129      -0.035       0.259
end_2026_08                             0.0047      0.079      0.059      0.953      -0.157       0.166
rebuilt                                 0.3493      0.102      3.432      0.002       0.142       0.557
==============================================================================
Omnibus:                      496.699   Durbin-Watson:                   1.842
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              744.873
Skew:                           0.731   Prob(JB):                    1.79e-162
Kurtosis:                       4.149   Cond. No.                         601.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 64. CHECK latest balance sheet | P/E | H2a (M4)

Relates to Section 3.3.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.285
Model:                            OLS   Adj. R-squared:                  0.282
Method:                 Least Squares   F-statistic:                     208.4
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           8.22e-28
Time:                        11:09:23   Log-Likelihood:                -6030.2
No. Observations:                5167   AIC:                         1.211e+04
Df Residuals:                    5144   BIC:                         1.226e+04
Df Model:                          22                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.0151      1.265      3.174      0.003       1.435       6.595
C(sector)[T.Communication Services]     0.0730      0.058      1.249      0.221      -0.046       0.192
C(sector)[T.Consumer Cyclical]         -0.0088      0.072     -0.122      0.903      -0.156       0.138
C(sector)[T.Consumer Defensive]         0.0599      0.052      1.151      0.258      -0.046       0.166
C(sector)[T.Energy]                    -0.2127      0.084     -2.532      0.017      -0.384      -0.041
C(sector)[T.Healthcare]                 0.2428      0.059      4.138      0.000       0.123       0.363
C(sector)[T.Industrials]                0.1050      0.061      1.719      0.096      -0.020       0.230
C(sector)[T.Real Estate]               -0.2403      0.098     -2.450      0.020      -0.440      -0.040
C(sector)[T.Technology]                 0.5369      0.099      5.421      0.000       0.335       0.739
C(sector)[T.Utilities]                 -0.0844      0.042     -2.007      0.053      -0.170       0.001
size                                   -0.1551      0.051     -3.031      0.005      -0.260      -0.051
leverage                               -0.1957      0.092     -2.138      0.040      -0.382      -0.009
roa                                    -5.9772      0.944     -6.332      0.000      -7.902      -4.052
growth                                  0.3934      0.050      7.866      0.000       0.291       0.495
corruption_avg5                        -0.0579      0.100     -0.577      0.568      -0.263       0.147
growth_avg5                             0.2081      0.031      6.700      0.000       0.145       0.271
inflation_avg5                         -0.0123      0.003     -4.766      0.000      -0.018      -0.007
ln_gdppc_avg5                           0.2533      0.079      3.209      0.003       0.092       0.414
disclosure_last                        -0.0564      0.017     -3.315      0.002      -0.091      -0.022
end_2026_05                             0.0512      0.224      0.229      0.821      -0.405       0.508
end_2026_07                             0.1066      0.065      1.651      0.109      -0.025       0.238
end_2026_08                             0.0035      0.079      0.044      0.965      -0.158       0.165
rebuilt                                 0.3186      0.094      3.389      0.002       0.127       0.510
==============================================================================
Omnibus:                      503.634   Durbin-Watson:                   1.854
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              755.315
Skew:                           0.740   Prob(JB):                    9.67e-165
Kurtosis:                       4.149   Cond. No.                         640.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 65. CHECK final sample, country variables | EV/Sales | M2 with income instead of corruption

Relates to Section 3.2, income in place of corruption.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.267
Model:                            OLS   Adj. R-squared:                  0.264
Method:                 Least Squares   F-statistic:                     1529.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           9.56e-40
Time:                        11:09:25   Log-Likelihood:                -7614.4
No. Observations:                5413   AIC:                         1.527e+04
Df Residuals:                    5392   BIC:                         1.541e+04
Df Model:                          20                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               0.2103      1.733      0.121      0.904      -3.328       3.749
C(sector)[T.Communication Services]     0.3120      0.101      3.082      0.004       0.105       0.519
C(sector)[T.Consumer Cyclical]         -0.3041      0.093     -3.279      0.003      -0.493      -0.115
C(sector)[T.Consumer Defensive]        -0.2418      0.121     -2.000      0.055      -0.489       0.005
C(sector)[T.Energy]                     0.0157      0.096      0.164      0.871      -0.180       0.211
C(sector)[T.Healthcare]                 0.5707      0.080      7.157      0.000       0.408       0.734
C(sector)[T.Industrials]                0.0937      0.084      1.111      0.275      -0.079       0.266
C(sector)[T.Real Estate]                0.8953      0.139      6.459      0.000       0.612       1.178
C(sector)[T.Technology]                 0.6673      0.107      6.213      0.000       0.448       0.887
C(sector)[T.Utilities]                  0.8001      0.112      7.128      0.000       0.571       1.029
size                                   -0.1723      0.080     -2.147      0.040      -0.336      -0.008
leverage                                0.8711      0.142      6.130      0.000       0.581       1.161
roa                                     1.1878      0.338      3.518      0.001       0.498       1.877
growth                                  0.6048      0.075      8.033      0.000       0.451       0.759
ln_gdppc_avg5                           0.2938      0.070      4.185      0.000       0.150       0.437
growth_avg5                             0.2082      0.037      5.625      0.000       0.133       0.284
inflation_avg5                         -0.0092      0.002     -3.748      0.001      -0.014      -0.004
end_2026_05                            -0.1115      0.198     -0.562      0.578      -0.517       0.294
end_2026_07                             0.1124      0.127      0.888      0.382      -0.146       0.371
end_2026_08                            -0.3677      0.075     -4.887      0.000      -0.521      -0.214
rebuilt                                 0.3227      0.149      2.160      0.039       0.018       0.628
==============================================================================
Omnibus:                       46.045   Durbin-Watson:                   1.877
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               69.739
Skew:                           0.062   Prob(JB):                     7.19e-16
Kurtosis:                       3.542   Cond. No.                         557.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 66. CHECK final sample, country variables | EV/EBITDA | M2 with income instead of corruption

Relates to Section 3.2, income in place of corruption.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.250
Model:                            OLS   Adj. R-squared:                  0.247
Method:                 Least Squares   F-statistic:                     174.5
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.10e-25
Time:                        11:09:33   Log-Likelihood:                -5902.9
No. Observations:                5030   AIC:                         1.185e+04
Df Residuals:                    5009   BIC:                         1.198e+04
Df Model:                          20                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.5296      1.599      1.582      0.124      -0.735       5.794
C(sector)[T.Communication Services]    -0.0303      0.094     -0.323      0.749      -0.222       0.161
C(sector)[T.Consumer Cyclical]         -0.0750      0.077     -0.977      0.336      -0.232       0.082
C(sector)[T.Consumer Defensive]         0.0532      0.049      1.079      0.289      -0.047       0.154
C(sector)[T.Energy]                    -0.3529      0.063     -5.565      0.000      -0.482      -0.223
C(sector)[T.Healthcare]                 0.3460      0.073      4.761      0.000       0.198       0.494
C(sector)[T.Industrials]                0.1783      0.041      4.388      0.000       0.095       0.261
C(sector)[T.Real Estate]                0.2428      0.080      3.033      0.005       0.079       0.406
C(sector)[T.Technology]                 0.7009      0.118      5.963      0.000       0.461       0.941
C(sector)[T.Utilities]                  0.0831      0.076      1.087      0.286      -0.073       0.239
size                                   -0.1402      0.065     -2.170      0.038      -0.272      -0.008
leverage                                0.4185      0.146      2.859      0.008       0.120       0.717
roa                                    -2.9133      0.934     -3.120      0.004      -4.820      -1.006
growth                                  0.3706      0.053      6.947      0.000       0.262       0.479
ln_gdppc_avg5                           0.2270      0.074      3.060      0.005       0.075       0.378
growth_avg5                             0.1675      0.029      5.766      0.000       0.108       0.227
inflation_avg5                         -0.0146      0.003     -5.472      0.000      -0.020      -0.009
end_2026_05                             0.0435      0.192      0.226      0.823      -0.349       0.436
end_2026_07                             0.2395      0.075      3.176      0.003       0.085       0.394
end_2026_08                            -0.0142      0.063     -0.227      0.822      -0.142       0.114
rebuilt                                 0.3542      0.130      2.722      0.011       0.088       0.620
==============================================================================
Omnibus:                      354.047   Durbin-Watson:                   1.867
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              596.176
Skew:                           0.536   Prob(JB):                    3.48e-130
Kurtosis:                       4.302   Cond. No.                         568.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 67. CHECK final sample, country variables | P/E | M2 with income instead of corruption

Relates to Section 3.2, income in place of corruption.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.282
Model:                            OLS   Adj. R-squared:                  0.279
Method:                 Least Squares   F-statistic:                     287.4
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           6.73e-29
Time:                        11:09:40   Log-Likelihood:                -5382.2
No. Observations:                4555   AIC:                         1.081e+04
Df Residuals:                    4534   BIC:                         1.094e+04
Df Model:                          20                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.4979      1.440      2.428      0.021       0.556       6.440
C(sector)[T.Communication Services]     0.0968      0.063      1.527      0.137      -0.033       0.226
C(sector)[T.Consumer Cyclical]         -0.0247      0.069     -0.359      0.722      -0.165       0.116
C(sector)[T.Consumer Defensive]         0.0557      0.052      1.067      0.294      -0.051       0.162
C(sector)[T.Energy]                    -0.1966      0.078     -2.529      0.017      -0.355      -0.038
C(sector)[T.Healthcare]                 0.2406      0.060      4.022      0.000       0.118       0.363
C(sector)[T.Industrials]                0.1051      0.065      1.608      0.118      -0.028       0.239
C(sector)[T.Real Estate]               -0.2457      0.083     -2.967      0.006      -0.415      -0.077
C(sector)[T.Technology]                 0.5865      0.089      6.627      0.000       0.406       0.767
C(sector)[T.Utilities]                 -0.0644      0.051     -1.254      0.219      -0.169       0.040
size                                   -0.1532      0.057     -2.709      0.011      -0.269      -0.038
leverage                               -0.1482      0.088     -1.684      0.103      -0.328       0.032
roa                                    -6.1108      1.022     -5.979      0.000      -8.198      -4.024
growth                                  0.3919      0.051      7.645      0.000       0.287       0.497
ln_gdppc_avg5                           0.2560      0.065      3.930      0.000       0.123       0.389
growth_avg5                             0.1834      0.032      5.656      0.000       0.117       0.250
inflation_avg5                         -0.0100      0.002     -4.225      0.000      -0.015      -0.005
end_2026_05                             0.0068      0.237      0.029      0.977      -0.478       0.492
end_2026_07                             0.1258      0.068      1.852      0.074      -0.013       0.265
end_2026_08                            -0.0336      0.095     -0.354      0.726      -0.228       0.160
rebuilt                                 0.3579      0.125      2.869      0.007       0.103       0.613
==============================================================================
Omnibus:                      494.099   Durbin-Watson:                   1.871
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              769.474
Skew:                           0.788   Prob(JB):                    8.14e-168
Kurtosis:                       4.254   Cond. No.                         560.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 68. CHECK September dispersion | EV/Sales | H2b (M5)

Relates to Section 2.2 and Section 3.3.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.333
Model:                            OLS   Adj. R-squared:                  0.325
Method:                 Least Squares   F-statistic:                     686.2
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           2.06e-34
Time:                        11:09:48   Log-Likelihood:                -4902.1
No. Observations:                3780   AIC:                             9904.
Df Residuals:                    3730   BIC:                         1.022e+04
Df Model:                          49                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.7856      1.052      4.548      0.000       2.636       6.935
C(sector)[T.Communication Services]     0.0978      0.098      0.996      0.327      -0.103       0.298
C(sector)[T.Consumer Cyclical]         -0.5594      0.081     -6.939      0.000      -0.724      -0.395
C(sector)[T.Consumer Defensive]        -0.4033      0.109     -3.699      0.001      -0.626      -0.181
C(sector)[T.Energy]                    -0.2246      0.071     -3.167      0.004      -0.369      -0.080
C(sector)[T.Healthcare]                 0.2553      0.069      3.683      0.001       0.114       0.397
C(sector)[T.Industrials]               -0.0347      0.078     -0.442      0.662      -0.195       0.126
C(sector)[T.Real Estate]                0.5502      0.185      2.982      0.006       0.173       0.927
C(sector)[T.Technology]                 0.4664      0.080      5.837      0.000       0.303       0.630
C(sector)[T.Utilities]                  0.7462      0.114      6.555      0.000       0.514       0.979
C(iso3)[T.BRA]                         -0.3393      0.047     -7.198      0.000      -0.436      -0.243
C(iso3)[T.CAN]                          0.3267      0.051      6.349      0.000       0.222       0.432
C(iso3)[T.CHE]                          0.5272      0.062      8.528      0.000       0.401       0.653
C(iso3)[T.CHN]                          0.3554      0.033     10.744      0.000       0.288       0.423
C(iso3)[T.DEU]                         -0.2533      0.062     -4.107      0.000      -0.379      -0.127
C(iso3)[T.DNK]                         -0.0058      0.040     -0.143      0.887      -0.088       0.077
C(iso3)[T.ESP]                         -0.1651      0.073     -2.272      0.030      -0.313      -0.017
C(iso3)[T.FIN]                         -0.0596      0.034     -1.735      0.093      -0.130       0.011
C(iso3)[T.FRA]                          0.0024      0.087      0.027      0.978      -0.175       0.179
C(iso3)[T.GBR]                          0.0333      0.064      0.518      0.608      -0.098       0.164
C(iso3)[T.GRC]                         -0.2450      0.040     -6.147      0.000      -0.326      -0.164
C(iso3)[T.HKG]                          0.1111      0.076      1.454      0.156      -0.045       0.267
C(iso3)[T.IDN]                         -0.4597      0.031    -14.752      0.000      -0.523      -0.396
C(iso3)[T.IND]                          0.3768      0.087      4.321      0.000       0.199       0.555
C(iso3)[T.IRL]                          0.3048      0.126      2.416      0.022       0.047       0.562
C(iso3)[T.ISR]                          1.2884      0.139      9.257      0.000       1.004       1.573
C(iso3)[T.ITA]                         -0.0762      0.055     -1.392      0.174      -0.188       0.036
C(iso3)[T.JPN]                         -0.0932      0.025     -3.798      0.001      -0.143      -0.043
C(iso3)[T.KOR]                         -0.4837      0.015    -33.107      0.000      -0.513      -0.454
C(iso3)[T.MEX]                          0.2097      0.060      3.492      0.002       0.087       0.332
C(iso3)[T.MYS]                         -0.0444      0.013     -3.549      0.001      -0.070      -0.019
C(iso3)[T.NLD]                          0.1574      0.073      2.143      0.040       0.007       0.307
C(iso3)[T.NOR]                          0.2110      0.029      7.207      0.000       0.151       0.271
C(iso3)[T.SAU]                          0.3510      0.043      8.152      0.000       0.263       0.439
C(iso3)[T.SGP]                          0.0970      0.029      3.336      0.002       0.038       0.156
C(iso3)[T.SWE]                          0.2809      0.035      7.978      0.000       0.209       0.353
C(iso3)[T.THA]                         -0.2750      0.028     -9.859      0.000      -0.332      -0.218
C(iso3)[T.TUR]                         -0.3073      0.025    -12.365      0.000      -0.358      -0.257
C(iso3)[T.USA]                          0.3348      0.061      5.525      0.000       0.211       0.459
C(iso3)[T.ZAF]                         -0.3565      0.045     -7.997      0.000      -0.447      -0.265
size                                   -0.2412      0.042     -5.791      0.000      -0.326      -0.156
leverage                                0.7391      0.147      5.012      0.000       0.438       1.040
roa                                     1.2298      0.349      3.525      0.001       0.517       1.942
growth                                  0.6944      0.054     12.838      0.000       0.584       0.805
ln_analysts                             0.3809      0.095      4.029      0.000       0.188       0.574
ln_dispersion                          -0.0346      0.047     -0.734      0.468      -0.131       0.062
end_2026_05                            -0.1669      0.281     -0.594      0.557      -0.741       0.407
end_2026_07                            -0.0039      0.060     -0.064      0.949      -0.127       0.120
end_2026_08                            -0.2122      0.033     -6.361      0.000      -0.280      -0.144
rebuilt                                 0.1361      0.072      1.896      0.068      -0.011       0.283
==============================================================================
Omnibus:                       87.391   Durbin-Watson:                   1.902
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              185.270
Skew:                           0.095   Prob(JB):                     5.88e-41
Kurtosis:                       4.068   Cond. No.                         774.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 69. C1 EV/Sales: control of corruption x disclosure index

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.270
Model:                            OLS   Adj. R-squared:                  0.266
Method:                 Least Squares   F-statistic:                     1445.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.06e-39
Time:                        10:45:03   Log-Likelihood:                -7603.3
No. Observations:                5413   AIC:                         1.525e+04
Df Residuals:                    5389   BIC:                         1.541e+04
Df Model:                          23                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                              -0.3501      1.863     -0.188      0.852      -4.155       3.455
C(sector)[T.Communication Services]     0.3047      0.100      3.049      0.005       0.101       0.509
C(sector)[T.Consumer Cyclical]         -0.3092      0.094     -3.284      0.003      -0.501      -0.117
C(sector)[T.Consumer Defensive]        -0.2494      0.122     -2.050      0.049      -0.498      -0.001
C(sector)[T.Energy]                     0.0233      0.096      0.242      0.811      -0.174       0.220
C(sector)[T.Healthcare]                 0.5535      0.084      6.612      0.000       0.383       0.724
C(sector)[T.Industrials]                0.0902      0.086      1.050      0.302      -0.085       0.266
C(sector)[T.Real Estate]                0.9035      0.141      6.429      0.000       0.616       1.190
C(sector)[T.Technology]                 0.6526      0.109      5.988      0.000       0.430       0.875
C(sector)[T.Utilities]                  0.7997      0.111      7.204      0.000       0.573       1.026
size                                   -0.1751      0.080     -2.197      0.036      -0.338      -0.012
leverage                                0.8360      0.149      5.620      0.000       0.532       1.140
roa                                     1.1949      0.348      3.438      0.002       0.485       1.905
growth                                  0.6038      0.075      8.071      0.000       0.451       0.757
end_2026_05                            -0.1131      0.213     -0.532      0.599      -0.548       0.321
end_2026_07                             0.1073      0.119      0.904      0.373      -0.135       0.350
end_2026_08                            -0.3538      0.071     -4.963      0.000      -0.499      -0.208
rebuilt                                 0.2877      0.151      1.903      0.067      -0.021       0.596
corruption_avg5                        -0.1629      0.131     -1.241      0.224      -0.431       0.105
growth_avg5                             0.1939      0.047      4.095      0.000       0.097       0.291
inflation_avg5                         -0.0114      0.003     -4.056      0.000      -0.017      -0.006
ln_gdppc_avg5                           0.3847      0.097      3.956      0.000       0.186       0.583
disclosure_last                        -0.0161      0.024     -0.661      0.514      -0.066       0.034
inter                                  -0.0248      0.019     -1.338      0.191      -0.063       0.013
==============================================================================
Omnibus:                       49.261   Durbin-Watson:                   1.878
Prob(Omnibus):                  0.000   Jarque-Bera (JB):               75.098
Skew:                           0.071   Prob(JB):                     4.93e-17
Kurtosis:                       3.560   Cond. No.                         884.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 70. C2 EV/Sales: control of corruption x ln analysts

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.315
Model:                            OLS   Adj. R-squared:                  0.311
Method:                 Least Squares   F-statistic:                     1072.
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           9.27e-38
Time:                        10:45:03   Log-Likelihood:                -5990.2
No. Observations:                4479   AIC:                         1.203e+04
Df Residuals:                    4455   BIC:                         1.218e+04
Df Model:                          23                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.1812      1.412      1.545      0.133      -0.701       5.064
C(sector)[T.Communication Services]     0.1726      0.110      1.567      0.128      -0.052       0.398
C(sector)[T.Consumer Cyclical]         -0.4701      0.080     -5.912      0.000      -0.632      -0.308
C(sector)[T.Consumer Defensive]        -0.3397      0.111     -3.072      0.004      -0.565      -0.114
C(sector)[T.Energy]                    -0.0864      0.075     -1.148      0.260      -0.240       0.067
C(sector)[T.Healthcare]                 0.3932      0.084      4.678      0.000       0.222       0.565
C(sector)[T.Industrials]                0.0322      0.073      0.438      0.664      -0.118       0.182
C(sector)[T.Real Estate]                0.7689      0.142      5.420      0.000       0.479       1.059
C(sector)[T.Technology]                 0.5404      0.111      4.870      0.000       0.314       0.767
C(sector)[T.Utilities]                  0.8031      0.117      6.861      0.000       0.564       1.042
size                                   -0.2347      0.057     -4.115      0.000      -0.351      -0.118
leverage                                0.8218      0.181      4.547      0.000       0.453       1.191
roa                                     1.2772      0.314      4.066      0.000       0.636       1.919
growth                                  0.6413      0.045     14.329      0.000       0.550       0.733
end_2026_05                            -0.0312      0.235     -0.133      0.895      -0.511       0.448
end_2026_07                             0.0498      0.092      0.540      0.593      -0.139       0.238
end_2026_08                            -0.2079      0.065     -3.184      0.003      -0.341      -0.075
rebuilt                                 0.2458      0.126      1.944      0.061      -0.012       0.504
corruption_avg5                        -0.0820      0.110     -0.744      0.462      -0.307       0.143
growth_avg5                             0.1356      0.040      3.413      0.002       0.054       0.217
inflation_avg5                         -0.0161      0.002     -7.307      0.000      -0.021      -0.012
ln_gdppc_avg5                           0.2325      0.073      3.200      0.003       0.084       0.381
ln_analysts                             0.2595      0.034      7.738      0.000       0.191       0.328
inter                                   0.2364      0.051      4.677      0.000       0.133       0.340
==============================================================================
Omnibus:                       70.330   Durbin-Watson:                   1.923
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              129.831
Skew:                           0.069   Prob(JB):                     6.42e-29
Kurtosis:                       3.823   Cond. No.                         752.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 71. C3 EV/Sales: ln dispersion x control of corruption

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.331
Model:                            OLS   Adj. R-squared:                  0.323
Method:                 Least Squares   F-statistic:                     543.7
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           5.01e-33
Time:                        10:45:03   Log-Likelihood:                -5185.7
No. Observations:                3972   AIC:                         1.047e+04
Df Residuals:                    3921   BIC:                         1.079e+04
Df Model:                          50                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.8430      1.080      4.485      0.000       2.638       7.048
C(sector)[T.Communication Services]     0.1125      0.098      1.148      0.260      -0.088       0.313
C(sector)[T.Consumer Cyclical]         -0.5443      0.083     -6.524      0.000      -0.715      -0.374
C(sector)[T.Consumer Defensive]        -0.3970      0.097     -4.075      0.000      -0.596      -0.198
C(sector)[T.Energy]                    -0.1934      0.069     -2.795      0.009      -0.335      -0.052
C(sector)[T.Healthcare]                 0.2791      0.074      3.786      0.001       0.129       0.430
C(sector)[T.Industrials]               -0.0257      0.079     -0.327      0.746      -0.186       0.135
C(sector)[T.Real Estate]                0.6325      0.181      3.498      0.001       0.263       1.002
C(sector)[T.Technology]                 0.4625      0.082      5.651      0.000       0.295       0.630
C(sector)[T.Utilities]                  0.7645      0.108      7.105      0.000       0.545       0.984
C(iso3)[T.BRA]                         -0.1919      0.056     -3.426      0.002      -0.306      -0.078
C(iso3)[T.CAN]                          0.3686      0.074      4.987      0.000       0.218       0.520
C(iso3)[T.CHE]                          0.5392      0.073      7.352      0.000       0.389       0.689
C(iso3)[T.CHN]                          0.3998      0.031     13.091      0.000       0.337       0.462
C(iso3)[T.DEU]                         -0.2180      0.074     -2.943      0.006      -0.369      -0.067
C(iso3)[T.DNK]                          0.1673      0.046      3.635      0.001       0.073       0.261
C(iso3)[T.ESP]                         -0.1864      0.090     -2.078      0.046      -0.370      -0.003
C(iso3)[T.FIN]                         -0.0449      0.047     -0.959      0.345      -0.140       0.051
C(iso3)[T.FRA]                         -0.0015      0.103     -0.014      0.989      -0.211       0.208
C(iso3)[T.GBR]                          0.1054      0.077      1.364      0.183      -0.052       0.263
C(iso3)[T.GRC]                         -0.0598      0.036     -1.640      0.112      -0.134       0.015
C(iso3)[T.HKG]                          0.1346      0.094      1.427      0.164      -0.058       0.327
C(iso3)[T.IDN]                         -0.4053      0.031    -13.175      0.000      -0.468      -0.342
C(iso3)[T.IND]                          0.5030      0.063      8.002      0.000       0.375       0.631
C(iso3)[T.IRL]                          0.3504      0.133      2.633      0.013       0.079       0.622
C(iso3)[T.ISR]                          0.6743      0.039     17.464      0.000       0.595       0.753
C(iso3)[T.ITA]                         -0.0417      0.076     -0.545      0.590      -0.198       0.115
C(iso3)[T.JPN]                         -0.0278      0.033     -0.843      0.406      -0.095       0.040
C(iso3)[T.KOR]                         -0.4653      0.027    -17.122      0.000      -0.521      -0.410
C(iso3)[T.MEX]                          0.2841      0.067      4.241      0.000       0.147       0.421
C(iso3)[T.MYS]                         -0.0522      0.024     -2.154      0.039      -0.102      -0.003
C(iso3)[T.NLD]                          0.2825      0.088      3.219      0.003       0.103       0.462
C(iso3)[T.NOR]                          0.2459      0.035      6.979      0.000       0.174       0.318
C(iso3)[T.SAU]                          0.3052      0.037      8.232      0.000       0.229       0.381
C(iso3)[T.SGP]                          0.1643      0.045      3.627      0.001       0.072       0.257
C(iso3)[T.SWE]                          0.3373      0.047      7.115      0.000       0.241       0.434
C(iso3)[T.THA]                         -0.2830      0.046     -6.160      0.000      -0.377      -0.189
C(iso3)[T.TUR]                         -0.2975      0.020    -14.589      0.000      -0.339      -0.256
C(iso3)[T.USA]                          0.3724      0.076      4.902      0.000       0.217       0.528
C(iso3)[T.ZAF]                         -0.3123      0.046     -6.795      0.000      -0.406      -0.218
size                                   -0.2447      0.043     -5.707      0.000      -0.332      -0.157
leverage                                0.7300      0.145      5.038      0.000       0.434       1.026
roa                                     1.1719      0.328      3.568      0.001       0.501       1.843
growth                                  0.6800      0.052     13.169      0.000       0.575       0.785
end_2026_05                            -0.1195      0.269     -0.445      0.660      -0.668       0.429
end_2026_07                            -0.0396      0.085     -0.468      0.643      -0.213       0.133
end_2026_08                            -0.2592      0.035     -7.400      0.000      -0.331      -0.188
rebuilt                                 0.1479      0.066      2.252      0.032       0.014       0.282
ln_analysts                             0.3814      0.093      4.115      0.000       0.192       0.571
ln_dispersion                          -0.0156      0.062     -0.252      0.803      -0.142       0.111
inter                                   0.0844      0.024      3.559      0.001       0.036       0.133
==============================================================================
Omnibus:                       96.029   Durbin-Watson:                   1.912
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              201.807
Skew:                           0.117   Prob(JB):                     1.51e-44
Kurtosis:                       4.079   Cond. No.                         705.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 72. C1 EV/EBITDA: control of corruption x disclosure index

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.257
Model:                            OLS   Adj. R-squared:                  0.254
Method:                 Least Squares   F-statistic:                     424.5
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           9.62e-32
Time:                        10:45:05   Log-Likelihood:                -5879.5
No. Observations:                5030   AIC:                         1.181e+04
Df Residuals:                    5006   BIC:                         1.196e+04
Df Model:                          23                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               1.1807      1.832      0.644      0.524      -2.561       4.923
C(sector)[T.Communication Services]    -0.0319      0.091     -0.349      0.729      -0.219       0.155
C(sector)[T.Consumer Cyclical]         -0.0757      0.074     -1.025      0.313      -0.227       0.075
C(sector)[T.Consumer Defensive]         0.0498      0.048      1.041      0.306      -0.048       0.147
C(sector)[T.Energy]                    -0.3376      0.070     -4.842      0.000      -0.480      -0.195
C(sector)[T.Healthcare]                 0.3323      0.068      4.857      0.000       0.193       0.472
C(sector)[T.Industrials]                0.1779      0.038      4.621      0.000       0.099       0.256
C(sector)[T.Real Estate]                0.2630      0.083      3.158      0.004       0.093       0.433
C(sector)[T.Technology]                 0.6884      0.119      5.784      0.000       0.445       0.931
C(sector)[T.Utilities]                  0.0886      0.078      1.142      0.262      -0.070       0.247
size                                   -0.1425      0.064     -2.229      0.033      -0.273      -0.012
leverage                                0.4103      0.168      2.443      0.021       0.067       0.753
roa                                    -2.8663      0.934     -3.070      0.005      -4.773      -0.960
growth                                  0.3729      0.054      6.933      0.000       0.263       0.483
end_2026_05                             0.0269      0.206      0.131      0.897      -0.394       0.448
end_2026_07                             0.2347      0.073      3.207      0.003       0.085       0.384
end_2026_08                             0.0024      0.061      0.039      0.969      -0.122       0.127
rebuilt                                 0.3140      0.139      2.258      0.031       0.030       0.598
corruption_avg5                        -0.2048      0.132     -1.552      0.131      -0.474       0.065
growth_avg5                             0.1256      0.035      3.552      0.001       0.053       0.198
inflation_avg5                         -0.0156      0.003     -5.697      0.000      -0.021      -0.010
ln_gdppc_avg5                           0.3700      0.130      2.847      0.008       0.105       0.635
disclosure_last                         0.0248      0.018      1.339      0.191      -0.013       0.063
inter                                  -0.0496      0.014     -3.607      0.001      -0.078      -0.022
==============================================================================
Omnibus:                      359.924   Durbin-Watson:                   1.874
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              607.788
Skew:                           0.542   Prob(JB):                    1.05e-132
Kurtosis:                       4.313   Cond. No.                         877.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 73. C2 EV/EBITDA: control of corruption x ln analysts

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.274
Model:                            OLS   Adj. R-squared:                  0.270
Method:                 Least Squares   F-statistic:                     256.6
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.75e-28
Time:                        10:45:05   Log-Likelihood:                -4699.5
No. Observations:                4211   AIC:                             9447.
Df Residuals:                    4187   BIC:                             9599.
Df Model:                          23                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               3.0937      1.561      1.982      0.057      -0.093       6.281
C(sector)[T.Communication Services]    -0.0838      0.090     -0.929      0.361      -0.268       0.101
C(sector)[T.Consumer Cyclical]         -0.1142      0.091     -1.259      0.218      -0.299       0.071
C(sector)[T.Consumer Defensive]         0.0339      0.045      0.755      0.456      -0.058       0.126
C(sector)[T.Energy]                    -0.3719      0.066     -5.632      0.000      -0.507      -0.237
C(sector)[T.Healthcare]                 0.2954      0.067      4.414      0.000       0.159       0.432
C(sector)[T.Industrials]                0.1835      0.048      3.818      0.001       0.085       0.282
C(sector)[T.Real Estate]                0.3211      0.099      3.252      0.003       0.119       0.523
C(sector)[T.Technology]                 0.6606      0.115      5.760      0.000       0.426       0.895
C(sector)[T.Utilities]                  0.1041      0.078      1.339      0.191      -0.055       0.263
size                                   -0.1741      0.043     -4.086      0.000      -0.261      -0.087
leverage                                0.3393      0.195      1.739      0.092      -0.059       0.738
roa                                    -2.6102      0.679     -3.845      0.001      -3.997      -1.224
growth                                  0.3659      0.058      6.285      0.000       0.247       0.485
end_2026_05                             0.1303      0.211      0.619      0.541      -0.300       0.560
end_2026_07                             0.1900      0.072      2.632      0.013       0.043       0.337
end_2026_08                             0.0777      0.088      0.887      0.382      -0.101       0.257
rebuilt                                 0.2679      0.110      2.428      0.021       0.043       0.493
corruption_avg5                        -0.1438      0.139     -1.031      0.311      -0.429       0.141
growth_avg5                             0.0983      0.042      2.363      0.025       0.013       0.183
inflation_avg5                         -0.0211      0.003     -6.354      0.000      -0.028      -0.014
ln_gdppc_avg5                           0.2531      0.123      2.062      0.048       0.002       0.504
ln_analysts                             0.1597      0.041      3.877      0.001       0.076       0.244
inter                                   0.2081      0.032      6.528      0.000       0.143       0.273
==============================================================================
Omnibus:                      359.371   Durbin-Watson:                   1.914
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              703.517
Skew:                           0.575   Prob(JB):                    1.71e-153
Kurtosis:                       4.640   Cond. No.                         757.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 74. C3 EV/EBITDA: ln dispersion x control of corruption

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.318
Model:                            OLS   Adj. R-squared:                  0.309
Method:                 Least Squares   F-statistic:                     137.1
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           3.92e-24
Time:                        10:45:05   Log-Likelihood:                -3931.4
No. Observations:                3739   AIC:                             7965.
Df Residuals:                    3688   BIC:                             8282.
Df Model:                          50                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               5.8338      0.727      8.022      0.000       4.349       7.319
C(sector)[T.Communication Services]    -0.1416      0.094     -1.506      0.143      -0.334       0.050
C(sector)[T.Consumer Cyclical]         -0.1902      0.080     -2.390      0.023      -0.353      -0.028
C(sector)[T.Consumer Defensive]        -0.0081      0.047     -0.174      0.863      -0.103       0.087
C(sector)[T.Energy]                    -0.4056      0.086     -4.715      0.000      -0.581      -0.230
C(sector)[T.Healthcare]                 0.2037      0.077      2.651      0.013       0.047       0.361
C(sector)[T.Industrials]                0.1595      0.051      3.153      0.004       0.056       0.263
C(sector)[T.Real Estate]                0.2660      0.116      2.291      0.029       0.029       0.503
C(sector)[T.Technology]                 0.5406      0.113      4.777      0.000       0.309       0.772
C(sector)[T.Utilities]                  0.1202      0.062      1.939      0.062      -0.006       0.247
C(iso3)[T.BRA]                         -0.2976      0.040     -7.423      0.000      -0.380      -0.216
C(iso3)[T.CAN]                          0.2774      0.039      7.204      0.000       0.199       0.356
C(iso3)[T.CHE]                          0.5315      0.049     10.783      0.000       0.431       0.632
C(iso3)[T.CHN]                          0.5915      0.038     15.656      0.000       0.514       0.669
C(iso3)[T.DEU]                          0.0048      0.035      0.137      0.892      -0.066       0.076
C(iso3)[T.DNK]                          0.2090      0.046      4.504      0.000       0.114       0.304
C(iso3)[T.ESP]                         -0.0620      0.058     -1.074      0.291      -0.180       0.056
C(iso3)[T.FIN]                          0.3094      0.023     13.250      0.000       0.262       0.357
C(iso3)[T.FRA]                          0.1466      0.050      2.915      0.007       0.044       0.249
C(iso3)[T.GBR]                          0.1676      0.048      3.473      0.002       0.069       0.266
C(iso3)[T.GRC]                         -0.0042      0.042     -0.100      0.921      -0.091       0.082
C(iso3)[T.HKG]                          0.2276      0.049      4.619      0.000       0.127       0.328
C(iso3)[T.IDN]                         -0.3241      0.019    -17.213      0.000      -0.363      -0.286
C(iso3)[T.IND]                          0.5743      0.074      7.735      0.000       0.423       0.726
C(iso3)[T.IRL]                          0.4558      0.097      4.711      0.000       0.258       0.653
C(iso3)[T.ISR]                          0.7367      0.055     13.303      0.000       0.624       0.850
C(iso3)[T.ITA]                          0.0130      0.052      0.252      0.803      -0.092       0.118
C(iso3)[T.JPN]                          0.3346      0.024     13.780      0.000       0.285       0.384
C(iso3)[T.KOR]                         -0.1832      0.015    -11.960      0.000      -0.214      -0.152
C(iso3)[T.MEX]                         -0.0221      0.036     -0.612      0.545      -0.096       0.052
C(iso3)[T.MYS]                          0.0868      0.023      3.797      0.001       0.040       0.134
C(iso3)[T.NLD]                          0.3389      0.035      9.553      0.000       0.266       0.411
C(iso3)[T.NOR]                         -0.0429      0.032     -1.360      0.184      -0.107       0.022
C(iso3)[T.SAU]                          0.2932      0.027     10.712      0.000       0.237       0.349
C(iso3)[T.SGP]                          0.2634      0.023     11.657      0.000       0.217       0.310
C(iso3)[T.SWE]                          0.5043      0.028     18.235      0.000       0.448       0.561
C(iso3)[T.THA]                         -0.0647      0.038     -1.693      0.101      -0.143       0.013
C(iso3)[T.TUR]                         -0.2748      0.030     -9.275      0.000      -0.335      -0.214
C(iso3)[T.USA]                          0.5989      0.045     13.353      0.000       0.507       0.690
C(iso3)[T.ZAF]                         -0.1921      0.039     -4.921      0.000      -0.272      -0.112
size                                   -0.1959      0.025     -7.947      0.000      -0.246      -0.146
leverage                                0.3564      0.207      1.725      0.095      -0.066       0.778
roa                                    -2.6011      0.503     -5.169      0.000      -3.629      -1.573
growth                                  0.4119      0.066      6.265      0.000       0.278       0.546
end_2026_05                            -0.0084      0.267     -0.031      0.975      -0.553       0.537
end_2026_07                             0.0896      0.048      1.851      0.074      -0.009       0.188
end_2026_08                            -0.1527      0.032     -4.813      0.000      -0.217      -0.088
rebuilt                                 0.1491      0.051      2.907      0.007       0.044       0.254
ln_analysts                             0.2879      0.084      3.415      0.002       0.116       0.460
ln_dispersion                           0.0132      0.053      0.250      0.805      -0.095       0.121
inter                                   0.0301      0.023      1.328      0.194      -0.016       0.076
==============================================================================
Omnibus:                      468.425   Durbin-Watson:                   1.889
Prob(Omnibus):                  0.000   Jarque-Bera (JB):             1086.646
Skew:                           0.735   Prob(JB):                    1.09e-236
Kurtosis:                       5.194   Cond. No.                         725.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 75. C1 P/E: control of corruption x disclosure index

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.290
Model:                            OLS   Adj. R-squared:                  0.287
Method:                 Least Squares   F-statistic:                     329.3
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           4.26e-30
Time:                        10:45:06   Log-Likelihood:                -5355.6
No. Observations:                4555   AIC:                         1.076e+04
Df Residuals:                    4531   BIC:                         1.091e+04
Df Model:                          23                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               2.9867      1.629      1.834      0.077      -0.340       6.313
C(sector)[T.Communication Services]     0.0957      0.063      1.527      0.137      -0.032       0.224
C(sector)[T.Consumer Cyclical]         -0.0263      0.068     -0.386      0.702      -0.165       0.113
C(sector)[T.Consumer Defensive]         0.0511      0.051      1.009      0.321      -0.052       0.155
C(sector)[T.Energy]                    -0.1806      0.079     -2.276      0.030      -0.343      -0.019
C(sector)[T.Healthcare]                 0.2221      0.057      3.927      0.000       0.107       0.338
C(sector)[T.Industrials]                0.1030      0.065      1.583      0.124      -0.030       0.236
C(sector)[T.Real Estate]               -0.2483      0.090     -2.747      0.010      -0.433      -0.064
C(sector)[T.Technology]                 0.5727      0.092      6.199      0.000       0.384       0.761
C(sector)[T.Utilities]                 -0.0568      0.056     -1.022      0.315      -0.170       0.057
size                                   -0.1564      0.056     -2.796      0.009      -0.271      -0.042
leverage                               -0.1737      0.099     -1.761      0.088      -0.375       0.028
roa                                    -6.1259      1.007     -6.084      0.000      -8.182      -4.069
growth                                  0.3953      0.053      7.432      0.000       0.287       0.504
end_2026_05                             0.0048      0.258      0.019      0.985      -0.522       0.532
end_2026_07                             0.1298      0.067      1.946      0.061      -0.006       0.266
end_2026_08                            -0.0135      0.091     -0.148      0.883      -0.200       0.173
rebuilt                                 0.3323      0.134      2.476      0.019       0.058       0.606
corruption_avg5                        -0.1485      0.135     -1.104      0.278      -0.423       0.126
growth_avg5                             0.1721      0.038      4.506      0.000       0.094       0.250
inflation_avg5                         -0.0116      0.003     -3.898      0.001      -0.018      -0.006
ln_gdppc_avg5                           0.3398      0.115      2.959      0.006       0.105       0.574
disclosure_last                        -0.0173      0.021     -0.841      0.407      -0.059       0.025
inter                                  -0.0452      0.016     -2.877      0.007      -0.077      -0.013
==============================================================================
Omnibus:                      495.761   Durbin-Watson:                   1.876
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              763.962
Skew:                           0.795   Prob(JB):                    1.28e-166
Kurtosis:                       4.225   Cond. No.                         869.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 76. C2 P/E: control of corruption x ln analysts

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.315
Model:                            OLS   Adj. R-squared:                  0.311
Method:                 Least Squares   F-statistic:                     361.2
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.07e-30
Time:                        10:45:07   Log-Likelihood:                -4237.1
No. Observations:                3855   AIC:                             8522.
Df Residuals:                    3831   BIC:                             8672.
Df Model:                          23                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               4.9246      1.072      4.592      0.000       2.734       7.115
C(sector)[T.Communication Services]     0.0192      0.073      0.262      0.795      -0.131       0.169
C(sector)[T.Consumer Cyclical]         -0.1239      0.077     -1.614      0.117      -0.281       0.033
C(sector)[T.Consumer Defensive]         0.0305      0.045      0.675      0.505      -0.062       0.123
C(sector)[T.Energy]                    -0.2337      0.065     -3.590      0.001      -0.367      -0.101
C(sector)[T.Healthcare]                 0.1677      0.046      3.607      0.001       0.073       0.263
C(sector)[T.Industrials]                0.0880      0.066      1.342      0.190      -0.046       0.222
C(sector)[T.Real Estate]               -0.2380      0.096     -2.467      0.020      -0.435      -0.041
C(sector)[T.Technology]                 0.5002      0.097      5.160      0.000       0.302       0.698
C(sector)[T.Utilities]                 -0.0877      0.072     -1.211      0.235      -0.236       0.060
size                                   -0.2116      0.025     -8.534      0.000      -0.262      -0.161
leverage                               -0.2073      0.106     -1.959      0.060      -0.423       0.009
roa                                    -6.1017      0.551    -11.076      0.000      -7.227      -4.977
growth                                  0.4179      0.050      8.332      0.000       0.315       0.520
end_2026_05                             0.1124      0.273      0.412      0.683      -0.444       0.669
end_2026_07                             0.0883      0.064      1.384      0.177      -0.042       0.218
end_2026_08                             0.0402      0.125      0.320      0.751      -0.216       0.296
rebuilt                                 0.2904      0.097      2.991      0.006       0.092       0.489
corruption_avg5                        -0.1054      0.123     -0.855      0.399      -0.357       0.146
growth_avg5                             0.1044      0.036      2.936      0.006       0.032       0.177
inflation_avg5                         -0.0151      0.002     -7.039      0.000      -0.019      -0.011
ln_gdppc_avg5                           0.2456      0.099      2.486      0.019       0.044       0.447
ln_analysts                             0.2109      0.022      9.710      0.000       0.167       0.255
inter                                   0.2239      0.035      6.446      0.000       0.153       0.295
==============================================================================
Omnibus:                      513.239   Durbin-Watson:                   1.922
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              972.412
Skew:                           0.845   Prob(JB):                    6.97e-212
Kurtosis:                       4.788   Cond. No.                         755.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 77. C3 P/E: ln dispersion x control of corruption

Relates to Appendix 5.

```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                  ln_dv   R-squared:                       0.348
Model:                            OLS   Adj. R-squared:                  0.338
Method:                 Least Squares   F-statistic:                     584.3
Date:                Fri, 11 Dec 2026   Prob (F-statistic):           1.70e-33
Time:                        10:45:07   Log-Likelihood:                -3602.0
No. Observations:                3434   AIC:                             7306.
Df Residuals:                    3383   BIC:                             7619.
Df Model:                          50                                         
Covariance Type:              cluster                                         
=======================================================================================================
                                          coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------------------
Intercept                               7.7855      0.459     16.953      0.000       6.848       8.723
C(sector)[T.Communication Services]     0.0068      0.075      0.091      0.928      -0.146       0.160
C(sector)[T.Consumer Cyclical]         -0.1535      0.070     -2.178      0.037      -0.297      -0.010
C(sector)[T.Consumer Defensive]         0.0119      0.054      0.221      0.826      -0.098       0.122
C(sector)[T.Energy]                    -0.3007      0.075     -4.014      0.000      -0.454      -0.148
C(sector)[T.Healthcare]                 0.1166      0.054      2.143      0.040       0.005       0.228
C(sector)[T.Industrials]                0.0722      0.070      1.031      0.311      -0.071       0.215
C(sector)[T.Real Estate]               -0.2586      0.121     -2.136      0.041      -0.506      -0.011
C(sector)[T.Technology]                 0.4464      0.105      4.249      0.000       0.232       0.661
C(sector)[T.Utilities]                 -0.0606      0.088     -0.687      0.497      -0.241       0.119
C(iso3)[T.BRA]                         -0.3965      0.029    -13.554      0.000      -0.456      -0.337
C(iso3)[T.CAN]                          0.2513      0.030      8.258      0.000       0.189       0.313
C(iso3)[T.CHE]                          0.5423      0.026     20.820      0.000       0.489       0.595
C(iso3)[T.CHN]                          0.2937      0.048      6.158      0.000       0.196       0.391
C(iso3)[T.DEU]                         -0.0757      0.017     -4.465      0.000      -0.110      -0.041
C(iso3)[T.DNK]                         -0.0820      0.034     -2.386      0.024      -0.152      -0.012
C(iso3)[T.ESP]                         -0.1949      0.048     -4.075      0.000      -0.293      -0.097
C(iso3)[T.FIN]                          0.2430      0.017     14.653      0.000       0.209       0.277
C(iso3)[T.FRA]                          0.0326      0.041      0.799      0.430      -0.051       0.116
C(iso3)[T.GBR]                          0.0867      0.044      1.955      0.060      -0.004       0.177
C(iso3)[T.GRC]                         -0.0199      0.045     -0.446      0.659      -0.111       0.071
C(iso3)[T.HKG]                         -0.2900      0.025    -11.605      0.000      -0.341      -0.239
C(iso3)[T.IDN]                         -0.6082      0.016    -38.561      0.000      -0.640      -0.576
C(iso3)[T.IND]                          0.4102      0.058      7.047      0.000       0.291       0.529
C(iso3)[T.IRL]                          0.3658      0.075      4.907      0.000       0.214       0.518
C(iso3)[T.ISR]                          0.5101      0.061      8.365      0.000       0.386       0.635
C(iso3)[T.ITA]                         -0.0451      0.036     -1.249      0.221      -0.119       0.029
C(iso3)[T.JPN]                         -0.0641      0.028     -2.279      0.030      -0.121      -0.007
C(iso3)[T.KOR]                         -0.4288      0.009    -49.011      0.000      -0.447      -0.411
C(iso3)[T.MEX]                         -0.1092      0.033     -3.350      0.002      -0.176      -0.043
C(iso3)[T.MYS]                         -0.1296      0.021     -6.274      0.000      -0.172      -0.087
C(iso3)[T.NLD]                          0.1515      0.022      6.785      0.000       0.106       0.197
C(iso3)[T.NOR]                         -0.1332      0.019     -7.169      0.000      -0.171      -0.095
C(iso3)[T.SAU]                          0.1055      0.019      5.547      0.000       0.067       0.144
C(iso3)[T.SGP]                         -0.0008      0.016     -0.052      0.959      -0.034       0.032
C(iso3)[T.SWE]                          0.3156      0.014     21.769      0.000       0.286       0.345
C(iso3)[T.THA]                         -0.3448      0.029    -11.771      0.000      -0.405      -0.285
C(iso3)[T.TUR]                         -0.3365      0.027    -12.500      0.000      -0.392      -0.282
C(iso3)[T.USA]                          0.3542      0.034     10.367      0.000       0.284       0.424
C(iso3)[T.ZAF]                         -0.2646      0.018    -14.533      0.000      -0.302      -0.227
size                                   -0.2285      0.012    -19.559      0.000      -0.252      -0.205
leverage                               -0.2414      0.086     -2.803      0.009      -0.417      -0.066
roa                                    -6.3011      0.397    -15.890      0.000      -7.111      -5.491
growth                                  0.4649      0.055      8.412      0.000       0.352       0.578
end_2026_05                             0.0018      0.315      0.006      0.995      -0.641       0.645
end_2026_07                            -0.0156      0.035     -0.447      0.658      -0.087       0.056
end_2026_08                            -0.1352      0.085     -1.587      0.123      -0.309       0.039
rebuilt                                 0.1961      0.041      4.754      0.000       0.112       0.280
ln_analysts                             0.3277      0.096      3.397      0.002       0.131       0.525
ln_dispersion                          -0.0055      0.057     -0.097      0.924      -0.121       0.110
inter                                   0.0456      0.021      2.198      0.036       0.003       0.088
==============================================================================
Omnibus:                      573.996   Durbin-Watson:                   1.935
Prob(Omnibus):                  0.000   Jarque-Bera (JB):             1245.925
Skew:                           0.974   Prob(JB):                    2.82e-271
Kurtosis:                       5.217   Cond. No.                         709.
==============================================================================
Notes:
[1] Standard Errors are robust to cluster correlation (cluster)
```

## Extract 78. WILD CLUSTER BOOTSTRAP: TESTS OF RECORD

Relates to Table 8 and Section 3.2 (H1 in M3, H2a in M4, H2b in M5).

```
TESTS OF RECORD (wild cluster bootstrap, 9999 draws)
hypothesis        dv    coef     se  p_cluster  p_wild_bootstrap  ci_low  ci_high    n  clusters                             reading
        H1  EV/Sales -0.1336 0.1219     0.2819            0.4283 -0.3825   0.1154 5413        31     not supported (not significant)
       H2a  EV/Sales -0.0332 0.0146     0.0304            0.1402 -0.0631  -0.0034 5413        31     not supported (not significant)
       H2b  EV/Sales -0.0191 0.0454     0.6771            0.6690 -0.1119   0.0737 3972        31 inconclusive (CI wider than +-0.05)
        H1 EV/EBITDA -0.1386 0.1333     0.3068            0.6169 -0.4109   0.1337 5030        31     not supported (not significant)
       H2a EV/EBITDA -0.0080 0.0180     0.6575            0.6956 -0.0447   0.0287 5030        31     not supported (not significant)
       H2b EV/EBITDA  0.0121 0.0467     0.7978            0.8503 -0.0832   0.1074 3739        31 inconclusive (CI wider than +-0.05)
        H1       P/E -0.0996 0.1353     0.4675            0.6115 -0.3759   0.1768 4555        31     not supported (not significant)
       H2a       P/E -0.0467 0.0216     0.0385            0.2046 -0.0908  -0.0026 4555        31     not supported (not significant)
       H2b       P/E -0.0077 0.0469     0.8705            0.8592 -0.1035   0.0881 3434        31 inconclusive (CI wider than +-0.05)
```

## Extract 79. WILD CLUSTER BOOTSTRAP: COUNTRY VARIABLES OF M2 AND M3

Relates to Section 3.2 (p_wcb = p-value from the wild cluster bootstrap) and the checks in Section 3.3.

```
COUNTRY VARIABLES OF M2 AND M3
              sample        dv                                model        variable   coef    se     p  p_wcb  adj_r2    sd    n  clusters
        final sample  EV/Sales                                   M2 corruption_avg5  0.256 0.085 0.005  0.002   0.251 0.723 5413        31
        final sample  EV/Sales                                   M2     growth_avg5  0.203 0.046 0.000  0.014   0.251 1.534 5413        31
        final sample  EV/Sales                                   M2  inflation_avg5 -0.004 0.004 0.302  0.899   0.251 6.625 5413        31
        final sample  EV/Sales M2 with income instead of corruption   ln_gdppc_avg5  0.294 0.070 0.000  0.003   0.264 0.826 5413        31
        final sample  EV/Sales M2 with income instead of corruption     growth_avg5  0.208 0.037 0.000  0.001   0.264 1.534 5413        31
        final sample  EV/Sales M2 with income instead of corruption  inflation_avg5 -0.009 0.002 0.001  0.921   0.264 6.625 5413        31
        final sample  EV/Sales                                   M3 corruption_avg5 -0.134 0.122 0.282  0.428   0.265 0.723 5413        31
        final sample  EV/Sales                                   M3   ln_gdppc_avg5  0.379 0.091 0.000  0.131   0.265 0.826 5413        31
        final sample  EV/Sales                                   M3     growth_avg5  0.189 0.041 0.000  0.001   0.265 1.534 5413        31
        final sample  EV/Sales                                   M3  inflation_avg5 -0.011 0.003 0.000  0.741   0.265 6.625 5413        31
  later price window  EV/Sales                                   M2 corruption_avg5  0.245 0.086 0.008  0.002   0.241 0.730 5107        31
  later price window  EV/Sales                                   M2     growth_avg5  0.184 0.045 0.000  0.018   0.241 1.536 5107        31
  later price window  EV/Sales                                   M2  inflation_avg5 -0.007 0.004 0.075  0.902   0.241 6.728 5107        31
  later price window  EV/Sales M2 with income instead of corruption   ln_gdppc_avg5  0.276 0.071 0.001  0.007   0.252 0.825 5107        31
  later price window  EV/Sales M2 with income instead of corruption     growth_avg5  0.188 0.036 0.000  0.002   0.252 1.536 5107        31
  later price window  EV/Sales M2 with income instead of corruption  inflation_avg5 -0.012 0.002 0.000  0.906   0.252 6.728 5107        31
  later price window  EV/Sales                                   M3 corruption_avg5 -0.114 0.127 0.378  0.506   0.253 0.730 5107        31
  later price window  EV/Sales                                   M3   ln_gdppc_avg5  0.349 0.096 0.001  0.214   0.253 0.825 5107        31
  later price window  EV/Sales                                   M3     growth_avg5  0.173 0.040 0.000  0.002   0.253 1.536 5107        31
  later price window  EV/Sales                                   M3  inflation_avg5 -0.013 0.003 0.000  0.749   0.253 6.728 5107        31
latest balance sheet  EV/Sales                                   M2 corruption_avg5  0.236 0.074 0.003  0.002   0.249 0.751 6063        32
latest balance sheet  EV/Sales                                   M2     growth_avg5  0.179 0.040 0.000  0.019   0.249 1.818 6063        32
latest balance sheet  EV/Sales                                   M2  inflation_avg5 -0.004 0.004 0.262  0.754   0.249 6.273 6063        32
latest balance sheet  EV/Sales M2 with income instead of corruption   ln_gdppc_avg5  0.274 0.067 0.000  0.001   0.262 1.029 6063        32
latest balance sheet  EV/Sales M2 with income instead of corruption     growth_avg5  0.216 0.036 0.000  0.000   0.262 1.818 6063        32
latest balance sheet  EV/Sales M2 with income instead of corruption  inflation_avg5 -0.009 0.003 0.007  0.912   0.262 6.273 6063        32
latest balance sheet  EV/Sales                                   M3 corruption_avg5 -0.031 0.090 0.732  0.771   0.262 0.751 6063        32
latest balance sheet  EV/Sales                                   M3   ln_gdppc_avg5  0.290 0.078 0.001  0.103   0.262 1.029 6063        32
latest balance sheet  EV/Sales                                   M3     growth_avg5  0.213 0.037 0.000  0.004   0.262 1.818 6063        32
latest balance sheet  EV/Sales                                   M3  inflation_avg5 -0.009 0.003 0.006  0.873   0.262 6.273 6063        32
        final sample EV/EBITDA                                   M2 corruption_avg5  0.184 0.069 0.013  0.013   0.233 0.728 5030        31
        final sample EV/EBITDA                                   M2     growth_avg5  0.160 0.029 0.000  0.003   0.233 1.541 5030        31
        final sample EV/EBITDA                                   M2  inflation_avg5 -0.011 0.003 0.002  0.579   0.233 6.732 5030        31
        final sample EV/EBITDA M2 with income instead of corruption   ln_gdppc_avg5  0.227 0.074 0.005  0.043   0.247 0.826 5030        31
        final sample EV/EBITDA M2 with income instead of corruption     growth_avg5  0.167 0.029 0.000  0.001   0.247 1.541 5030        31
        final sample EV/EBITDA M2 with income instead of corruption  inflation_avg5 -0.015 0.003 0.000  0.701   0.247 6.732 5030        31
        final sample EV/EBITDA                                   M3 corruption_avg5 -0.139 0.133 0.307  0.617   0.249 0.728 5030        31
        final sample EV/EBITDA                                   M3   ln_gdppc_avg5  0.316 0.124 0.017  0.477   0.249 0.826 5030        31
        final sample EV/EBITDA                                   M3     growth_avg5  0.148 0.033 0.000  0.004   0.249 1.541 5030        31
        final sample EV/EBITDA                                   M3  inflation_avg5 -0.016 0.003 0.000  0.603   0.249 6.732 5030        31
  later price window EV/EBITDA                                   M2 corruption_avg5  0.180 0.067 0.011  0.013   0.231 0.735 4743        31
  later price window EV/EBITDA                                   M2     growth_avg5  0.146 0.027 0.000  0.004   0.231 1.542 4743        31
  later price window EV/EBITDA                                   M2  inflation_avg5 -0.014 0.003 0.000  0.590   0.231 6.835 4743        31
  later price window EV/EBITDA M2 with income instead of corruption   ln_gdppc_avg5  0.217 0.074 0.006  0.046   0.243 0.827 4743        31
  later price window EV/EBITDA M2 with income instead of corruption     growth_avg5  0.153 0.028 0.000  0.003   0.243 1.542 4743        31
  later price window EV/EBITDA M2 with income instead of corruption  inflation_avg5 -0.017 0.003 0.000  0.690   0.243 6.835 4743        31
  later price window EV/EBITDA                                   M3 corruption_avg5 -0.124 0.137 0.374  0.678   0.245 0.735 4743        31
  later price window EV/EBITDA                                   M3   ln_gdppc_avg5  0.298 0.131 0.030  0.576   0.245 0.827 4743        31
  later price window EV/EBITDA                                   M3     growth_avg5  0.136 0.031 0.000  0.004   0.245 1.542 4743        31
  later price window EV/EBITDA                                   M3  inflation_avg5 -0.019 0.003 0.000  0.614   0.245 6.835 4743        31
latest balance sheet EV/EBITDA                                   M2 corruption_avg5  0.175 0.062 0.008  0.008   0.230 0.757 5663        32
latest balance sheet EV/EBITDA                                   M2     growth_avg5  0.152 0.023 0.000  0.002   0.230 1.838 5663        32
latest balance sheet EV/EBITDA                                   M2  inflation_avg5 -0.011 0.003 0.003  0.652   0.230 6.357 5663        32
latest balance sheet EV/EBITDA M2 with income instead of corruption   ln_gdppc_avg5  0.202 0.073 0.010  0.035   0.243 1.039 5663        32
latest balance sheet EV/EBITDA M2 with income instead of corruption     growth_avg5  0.179 0.029 0.000  0.001   0.243 1.838 5663        32
latest balance sheet EV/EBITDA M2 with income instead of corruption  inflation_avg5 -0.014 0.002 0.000  0.505   0.243 6.357 5663        32
latest balance sheet EV/EBITDA                                   M3 corruption_avg5 -0.022 0.095 0.821  0.881   0.243 0.757 5663        32
latest balance sheet EV/EBITDA                                   M3   ln_gdppc_avg5  0.213 0.104 0.049  0.324   0.243 1.039 5663        32
latest balance sheet EV/EBITDA                                   M3     growth_avg5  0.177 0.029 0.000  0.001   0.243 1.838 5663        32
latest balance sheet EV/EBITDA                                   M3  inflation_avg5 -0.014 0.002 0.000  0.437   0.243 6.357 5663        32
        final sample       P/E                                   M2 corruption_avg5  0.227 0.075 0.005  0.006   0.264 0.727 4555        31
        final sample       P/E                                   M2     growth_avg5  0.183 0.038 0.000  0.014   0.264 1.547 4555        31
        final sample       P/E                                   M2  inflation_avg5 -0.006 0.004 0.183  0.832   0.264 5.917 4555        31
        final sample       P/E M2 with income instead of corruption   ln_gdppc_avg5  0.256 0.065 0.000  0.010   0.279 0.828 4555        31
        final sample       P/E M2 with income instead of corruption     growth_avg5  0.183 0.032 0.000  0.002   0.279 1.547 4555        31
        final sample       P/E M2 with income instead of corruption  inflation_avg5 -0.010 0.002 0.000  0.853   0.279 5.917 4555        31
        final sample       P/E                                   M3 corruption_avg5 -0.100 0.135 0.468  0.611   0.280 0.727 4555        31
        final sample       P/E                                   M3   ln_gdppc_avg5  0.320 0.111 0.007  0.295   0.280 0.828 4555        31
        final sample       P/E                                   M3     growth_avg5  0.170 0.037 0.000  0.006   0.280 1.547 4555        31
        final sample       P/E                                   M3  inflation_avg5 -0.011 0.003 0.000  0.761   0.280 5.917 4555        31
  later price window       P/E                                   M2 corruption_avg5  0.219 0.075 0.006  0.006   0.261 0.735 4289        31
  later price window       P/E                                   M2     growth_avg5  0.167 0.037 0.000  0.013   0.261 1.551 4289        31
  later price window       P/E                                   M2  inflation_avg5 -0.009 0.004 0.045  0.856   0.261 6.050 4289        31
  later price window       P/E M2 with income instead of corruption   ln_gdppc_avg5  0.245 0.067 0.001  0.015   0.275 0.829 4289        31
  later price window       P/E M2 with income instead of corruption     growth_avg5  0.168 0.032 0.000  0.004   0.275 1.551 4289        31
  later price window       P/E M2 with income instead of corruption  inflation_avg5 -0.013 0.003 0.000  0.872   0.275 6.050 4289        31
  later price window       P/E                                   M3 corruption_avg5 -0.092 0.142 0.525  0.665   0.275 0.735 4289        31
  later price window       P/E                                   M3   ln_gdppc_avg5  0.305 0.119 0.016  0.374   0.275 0.829 4289        31
  later price window       P/E                                   M3     growth_avg5  0.156 0.036 0.000  0.005   0.275 1.551 4289        31
  later price window       P/E                                   M3  inflation_avg5 -0.014 0.003 0.000  0.822   0.275 6.050 4289        31
latest balance sheet       P/E                                   M2 corruption_avg5  0.217 0.067 0.003  0.005   0.262 0.758 5167        32
latest balance sheet       P/E                                   M2     growth_avg5  0.167 0.031 0.000  0.011   0.262 1.861 5167        32
latest balance sheet       P/E                                   M2  inflation_avg5 -0.006 0.004 0.156  0.721   0.262 5.576 5167        32
latest balance sheet       P/E M2 with income instead of corruption   ln_gdppc_avg5  0.230 0.063 0.001  0.005   0.275 1.052 5167        32
latest balance sheet       P/E M2 with income instead of corruption     growth_avg5  0.193 0.030 0.000  0.000   0.275 1.861 5167        32
latest balance sheet       P/E M2 with income instead of corruption  inflation_avg5 -0.009 0.003 0.007  0.901   0.275 5.576 5167        32
latest balance sheet       P/E                                   M3 corruption_avg5  0.012 0.096 0.905  0.927   0.275 0.758 5167        32
latest balance sheet       P/E                                   M3   ln_gdppc_avg5  0.224 0.088 0.017  0.191   0.275 1.052 5167        32
latest balance sheet       P/E                                   M3     growth_avg5  0.194 0.032 0.000  0.002   0.275 1.861 5167        32
latest balance sheet       P/E                                   M3  inflation_avg5 -0.009 0.003 0.007  0.854   0.275 5.576 5167        32
final sample: across 31 countries corruption vs income 0.875, vs disclosure -0.348
latest balance sheet: across 32 countries corruption vs income 0.876, vs disclosure -0.344
```
