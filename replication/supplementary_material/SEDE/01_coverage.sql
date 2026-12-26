-- Stack Overflow SEDE. Run first. Save a CSV with the header.
-- Use a new query or an unsaved copy. No account IDs or post bodies are returned.
DECLARE @last datetime=(SELECT MAX(CreationDate) FROM Posts WHERE PostTypeId IN (1,2));
SELECT DB_NAME() AS site, CONVERT(char(10),@last,23) AS last_post,
 YEAR(CreationDate) AS post_year, PostTypeId AS post_type,
 COUNT_BIG(*) AS posts,COUNT_BIG(DISTINCT OwnerUserId) AS owner_count,
 SUM(CASE WHEN OwnerUserId>0 THEN 0 ELSE 1 END) AS unlinked,
 COUNT(DISTINCT MONTH(CreationDate)) AS months_seen
FROM Posts
WHERE PostTypeId IN (1,2) AND CreationDate>='20190101' AND CreationDate<'20260101'
AND Id>0 AND Id NOT IN (1000000001,1000000010)
GROUP BY YEAR(CreationDate),PostTypeId ORDER BY post_year,post_type;
