DECLARE @lo int=2023, @hi int=2025;
IF NOT EXISTS (SELECT 1 FROM Posts WHERE PostTypeId IN(1,2)
 AND CreationDate>=DATEADD(day,30,DATEFROMPARTS(@hi+1,1,1)))
BEGIN RAISERROR('Insufficient follow-up',16,1); RETURN; END;

SELECT q.Id, YEAR(q.CreationDate) y,
 CASE WHEN q.OwnerUserId>0 THEN 1 ELSE 0 END known,
 MIN(DATEDIFF_BIG(ms,q.CreationDate,a.CreationDate)) dt,
 MIN(CASE WHEN q.OwnerUserId>0 AND a.OwnerUserId>0
 AND q.OwnerUserId<>a.OwnerUserId
 THEN DATEDIFF_BIG(ms,q.CreationDate,a.CreationDate) END) peer
INTO #q FROM Posts q
LEFT JOIN Posts a ON a.ParentId=q.Id AND a.PostTypeId=2
 AND a.CreationDate>=q.CreationDate
 AND a.CreationDate<=DATEADD(day,30,q.CreationDate)
 AND a.Id>0 AND a.Id NOT IN(1000000001,1000000010)
WHERE q.PostTypeId=1 AND q.Id>0 AND q.Id NOT IN(1000000001,1000000010)
 AND q.CreationDate>=DATEFROMPARTS(@lo,1,1)
 AND q.CreationDate<DATEFROMPARTS(@hi+1,1,1)
GROUP BY q.Id,q.CreationDate,q.OwnerUserId;

SELECT y AS post_year,COUNT(*) AS questions,SUM(known) AS known,
 COUNT(CASE WHEN dt<=86400000 THEN 1 END) AS any1,
 COUNT(CASE WHEN dt<=604800000 THEN 1 END) AS any7,
 COUNT(dt) AS any30,
 COUNT(CASE WHEN peer<=86400000 THEN 1 END) AS peer1,
 COUNT(CASE WHEN peer<=604800000 THEN 1 END) AS peer7,
 COUNT(peer) AS peer30
FROM #q GROUP BY y ORDER BY y;
