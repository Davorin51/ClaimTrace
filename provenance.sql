-- Any test-set comparison used to choose among variants breaks the protocol.
SELECT study FROM trials
GROUP BY study
HAVING count(*) > 1 AND sum(metric_source='test') > 0 AND sum(selected)=1;
