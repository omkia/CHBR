-- Stack Overflow SEDE. 2024 baseline and 2025 follow-up.
-- If a run times out, use 8 buckets, running Bucket 0 through 7 for the SAME year.
DECLARE @y int=2024, @k int=1, @b int=0;
IF @y NOT IN (2019,2020,2021,2022,2023,2024) OR @k NOT IN(1,2,4,8,16) OR @b<0 OR @b>=@k
BEGIN RAISERROR('Check year and bucket settings',16,1); RETURN; END;
DECLARE @s datetime=DATEFROMPARTS(@y,1,1), @t datetime=DATEFROMPARTS(@y+1,1,1), @e datetime=DATEFROMPARTS(@y+2,1,1);
IF NOT EXISTS (SELECT TOP(1) 1 FROM Posts WHERE CreationDate>=@e AND PostTypeId IN(1,2))
BEGIN RAISERROR('Follow-up is incomplete',16,1); RETURN; END;

-- Limit expensive joins to eligible accounts. Include one-answer controls.
SELECT OwnerUserId AS u,COUNT(*) AS n,SUM(CASE WHEN PostTypeId=2 THEN 1 ELSE 0 END) AS a
INTO #C
FROM Posts WHERE CreationDate>=@s AND CreationDate<@t AND PostTypeId IN (1,2)
 AND OwnerUserId>0 AND OwnerUserId % @k=@b AND Id>0 AND Id NOT IN (1000000001,1000000010)
GROUP BY OwnerUserId
HAVING COUNT(*) BETWEEN 6 AND 10 OR (COUNT(*) BETWEEN 1 AND 5 AND MIN(PostTypeId)=2);
CREATE UNIQUE CLUSTERED INDEX cx ON #C(u);

SELECT c.u, MAX(CASE WHEN p.CreationDate<@s THEN 1 ELSE 0 END) AS established
INTO #H FROM #C c JOIN Posts p ON p.OwnerUserId=c.u
WHERE p.CreationDate<@t AND p.PostTypeId IN(1,2) AND p.Id>0 AND p.Id NOT IN (1000000001,1000000010)
GROUP BY c.u;
CREATE UNIQUE CLUSTERED INDEX hx ON #H(u);

SELECT c.u,
 MAX(CASE WHEN p.CreationDate<@t AND p.PostTypeId=2 AND q.OwnerUserId=c.u THEN 1 ELSE 0 END) AS own_answer,
 SUM(CASE WHEN p.CreationDate>=@t THEN 1 ELSE 0 END) AS np,
 SUM(CASE WHEN p.CreationDate>=@t AND p.PostTypeId=2 THEN 1 ELSE 0 END) AS na,
 COUNT(DISTINCT CASE WHEN p.CreationDate>=@t AND p.PostTypeId=2 THEN MONTH(p.CreationDate) END) AS am,
 MAX(CASE WHEN p.CreationDate>=@t AND p.PostTypeId=2 AND q.OwnerUserId>0 AND q.OwnerUserId<>c.u THEN 1 ELSE 0 END) AS other_answer,
 MAX(CASE WHEN p.CreationDate>=@t AND p.PostTypeId=2 AND ISNULL(q.OwnerUserId,0)<=0 THEN 1 ELSE 0 END) AS unknown_parent
INTO #F
FROM #C c JOIN Posts p ON p.OwnerUserId=c.u
LEFT JOIN Posts q ON p.ParentId=q.Id AND q.PostTypeId=1
WHERE p.CreationDate>=@s AND p.CreationDate<@e AND p.PostTypeId IN (1,2)
 AND p.Id>0 AND p.Id NOT IN (1000000001,1000000010)
GROUP BY c.u;

SELECT DB_NAME() AS site,@y AS start_year,@k AS buckets,@b AS bucket,h.established,c.n AS volume,c.a AS answers,f.own_answer,
 COUNT(*) AS accounts, SUM(CASE WHEN f.np=0 THEN 1 ELSE 0 END) AS silent,
 SUM(CASE WHEN f.np>0 AND f.na=0 THEN 1 ELSE 0 END) AS q_only,
 SUM(CASE WHEN f.na>0 AND f.np=f.na THEN 1 ELSE 0 END) AS a_only,
 SUM(CASE WHEN f.na>0 AND f.np>f.na THEN 1 ELSE 0 END) AS both,
 SUM(f.other_answer) AS other_answer,
 SUM(CASE WHEN f.na>=2 THEN 1 ELSE 0 END) AS two_answers,
 SUM(CASE WHEN f.am>=2 THEN 1 ELSE 0 END) AS two_months,
 SUM(CASE WHEN f.unknown_parent=1 AND f.other_answer=0 THEN 1 ELSE 0 END) AS ambiguous
FROM #C c JOIN #H h ON h.u=c.u JOIN #F f ON f.u=c.u
GROUP BY h.established,c.n,c.a,f.own_answer
ORDER BY h.established,c.n,c.a,f.own_answer;

