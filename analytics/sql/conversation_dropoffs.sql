WITH session_steps AS (
    SELECT
        s.id AS session_id,
        m.created_at,
        ROW_NUMBER() OVER (PARTITION BY s.id ORDER BY m.created_at) AS step_number,
        m.metadata ->> 'flow_node' AS flow_node,
        m.sender
    FROM messages m
    JOIN conversation_sessions s ON s.id = m.session_id
    WHERE m.sender = 'bot'
)
SELECT
    flow_node,
    COUNT(DISTINCT session_id) AS sessions_reached,
    ROUND(
        COUNT(DISTINCT session_id)::numeric / NULLIF(total_sessions, 0) * 100,
        2
    ) AS reach_percent
FROM session_steps,
    (SELECT COUNT(DISTINCT id) AS total_sessions FROM conversation_sessions WHERE started_at >= NOW() - INTERVAL '7 days') agg
WHERE created_at >= NOW() - INTERVAL '7 days'
GROUP BY flow_node, total_sessions
ORDER BY reach_percent DESC;

