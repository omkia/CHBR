DECLARE @lo int=2023, @hi int=2024;
SELECT YEAR(CreationDate) y, OwnerUserId u, COUNT(*) v,
 CASE WHEN MIN(PostTypeId)=1 THEN 1 ELSE 0 END mixed
INTO #c FROM Posts
WHERE CreationDate>=DATEFROMPARTS(@lo,1,1)
 AND CreationDate<DATEFROMPARTS(@hi+1,1,1)
 AND OwnerUserId>0 AND PostTypeId IN(1,2)
 AND Id>0 AND Id NOT IN(1000000001,1000000010)
GROUP BY YEAR(CreationDate),OwnerUserId
HAVING COUNT(*) BETWEEN 2 AND 20 AND MAX(PostTypeId)=2;
CREATE UNIQUE CLUSTERED INDEX cx ON #c(u,y);

SELECT c.y,c.u,c.v,c.mixed,
 MAX(CASE WHEN p.CreationDate<DATEFROMPARTS(c.y,1,1)
 THEN 1 ELSE 0 END) established,
 MAX(CASE WHEN p.CreationDate>=DATEFROMPARTS(c.y+1,1,1)
 THEN 1 ELSE 0 END) returned,
 MAX(CASE WHEN p.CreationDate>=DATEFROMPARTS(c.y+1,1,1)
 AND p.PostTypeId=2 THEN 1 ELSE 0 END) answered
INTO #g FROM #c c JOIN Posts p ON p.OwnerUserId=c.u
WHERE p.PostTypeId IN(1,2) AND p.Id>0
 AND p.Id NOT IN(1000000001,1000000010)
 AND p.CreationDate<DATEFROMPARTS(c.y+2,1,1)
GROUP BY c.y,c.u,c.v,c.mixed;

SELECT y AS start_year,established,v AS volume,mixed,
 COUNT(*) AS accounts,SUM(returned) AS returned,
 SUM(answered) AS answered
FROM #g GROUP BY y,established,v,mixed
ORDER BY y,established,v,mixed;
