-- Compare only complete pairs with matching data partitions and compute budgets.
WITH pairs AS (
 SELECT a.study, a.seed, a.accuracy AS baseline, b.accuracy AS candidate,
        (a.split_hash=b.split_hash AND a.epochs=b.epochs) AS comparable
 FROM runs a JOIN runs b USING(study,seed)
 WHERE a.arm='base' AND b.arm='new'
), aggregates AS (
 SELECT study,count(*) AS pairs,sum(comparable) AS matched,
        avg(candidate-baseline) AS gain,
        max(candidate)-avg(baseline) AS peak_gain,
        min(candidate-baseline) AS worst,
        avg((candidate-baseline)*(candidate-baseline)) AS second_moment
 FROM pairs GROUP BY study
)
SELECT c.*, a.pairs,a.matched,a.gain,a.peak_gain,a.worst,a.second_moment
FROM claims c LEFT JOIN aggregates a USING(study)
ORDER BY c.study;
