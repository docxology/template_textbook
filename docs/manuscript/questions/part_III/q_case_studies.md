# Question Bank — Case Studies {#sec:q_part_III_case_studies}

Linked chapter: [@sec:part_III_case_studies]. Answers follow each question in
italics.

## Recall

1. How does the analysis compute the condition means and the overall spread?
   *(Answer: `textbook.analysis` uses NumPy to calculate condition means of
   $2.20$, $3.50$, and $4.95$ in dose order. For all six observations
   pooled together, `textbook.models.descriptive_statistics` returns the mean,
   population standard deviation, minimum, maximum, and count.)*
2. What do the slope and intercept of the fitted line
   [@eq:part_III_case_studies_fit] represent?
   *(Answer: the slope ($\approx 1.375$) is the fitted change in response per
   dose step. The intercept ($\approx 2.175$) is the fitted response at dose $0$.)*

## Application

3. The intercept ($2.175$) is close to the control mean ($2.20$). Why is this a
   useful check rather than a coincidence to ignore?
   *(Answer: their difference is the residual at dose $0$. Least squares fits
   all three means at once and does not require an exact match to the control.
   A large residual would warrant checking the inputs and the model fit.)*
4. The line predicts $\widehat{y}(3) = 6.3$. Why should this prediction be
   flagged?
   *(Answer: dose $3$ is outside the measured range $[0, 2]$. The extrapolation
   assumes that the fitted trend continues. If the response levels off, the
   line may overpredict.)*

## Synthesis

5. With only three averaged points the fit reports $R^2 = 0.999$. Explain why this
   is weak evidence and describe one experiment that would strengthen — or
   overturn — the linear conclusion.
   *(Answer: the fit estimates two parameters from three condition means,
   leaving one residual degree of freedom. The high $R^2$ describes the fit to
   those means and gives little evidence about new doses. Collect observations
   at additional doses, including higher doses where appropriate, to test for
   curvature and check whether the linear prediction generalises.)*
