-- Stack Overflow SEDE. Run together, or set both years to the same value.
DECLARE @lo int=2023, @hi int=2024;
SELECT YEAR(CreationDate) AS y, OwnerUserId AS u, COUNT(*) AS v,
 SUM(CASE WHEN PostTypeId=2 THEN 1 ELSE 0 END) AS a
INTO #c FROM Posts
WHERE CreationDate>=DATEFROMPARTS(@lo,1,1) AND CreationDate<DATEFROMPARTS(@hi+1,1,1)
 AND PostTypeId IN(1,2) AND OwnerUserId>0 AND Id>0 AND Id NOT IN (1000000001,1000000010)
GROUP BY YEAR(CreationDate),OwnerUserId
HAVING COUNT(*) BETWEEN 6 AND 10 AND MAX(PostTypeId)=2;
CREATE UNIQUE CLUSTERED INDEX cx ON #c(u,y);
SELECT c.y,c.u,c.v,CASE WHEN c.a=c.v THEN 0 ELSE 1 END AS mixed,
 CASE WHEN EXISTS(SELECT 1 FROM Posts h WHERE h.OwnerUserId=c.u
 AND h.CreationDate<DATEFROMPARTS(c.y,1,1) AND h.PostTypeId IN(1,2)
 AND h.Id>0 AND h.Id NOT IN (1000000001,1000000010)) THEN 1 ELSE 0 END AS established
INTO #b FROM #c c;
SELECT b.y,b.u,b.v,b.mixed,b.established,
 COUNT(DISTINCT q.OwnerUserId) AS recipients,
 MAX(CASE WHEN q.Id IS NOT NULL AND p.Score>0 THEN 1 ELSE 0 END) AS positive,
 MAX(CASE WHEN q.AcceptedAnswerId=p.Id THEN 1 ELSE 0 END) AS accepted
INTO #r FROM #b b
LEFT JOIN Posts p ON p.OwnerUserId=b.u AND p.PostTypeId=2
 AND p.CreationDate>=DATEFROMPARTS(b.y+1,1,1) AND p.CreationDate<DATEFROMPARTS(b.y+2,1,1)
 AND p.Id>0 AND p.Id NOT IN(1000000001,1000000010)
LEFT JOIN Posts q ON q.Id=p.ParentId AND q.PostTypeId=1 AND q.OwnerUserId>0 AND q.OwnerUserId<>b.u
GROUP BY b.y,b.u,b.v,b.mixed,b.established;
SELECT y AS start_year,established,v AS volume,mixed,COUNT(*) AS accounts,
 SUM(CASE WHEN recipients>0 THEN 1 ELSE 0 END) AS other_answer,
 SUM(positive) AS positive,SUM(accepted) AS accepted,
 SUM(CASE WHEN recipients>=2 THEN 1 ELSE 0 END) AS multiple
FROM #r GROUP BY y,established,v,mixed ORDER BY y,established,v,mixed;
