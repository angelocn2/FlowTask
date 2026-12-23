-- ============================================================================
-- 02_product_analysis.sql
-- Diagnóstico de Retenção e Conversão — FlowTask (App de Produtividade)
-- Dialeto: PostgreSQL / DuckDB compatível
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. FUNIL DE CONVERSÃO (Onde os usuários morrem)
-- ----------------------------------------------------------------------------
WITH user_funnel AS (
    SELECT
        u.user_id,
        MAX(CASE WHEN e.event_name = 'user_signed_up' THEN 1 ELSE 0 END) AS step_1_signup,
        MAX(CASE WHEN e.event_name = 'onboarding_completed' THEN 1 ELSE 0 END) AS step_2_onboarding,
        MAX(CASE WHEN e.event_name = 'task_created' THEN 1 ELSE 0 END) AS step_3_task_created,
        MAX(CASE WHEN e.event_name = 'task_completed' THEN 1 ELSE 0 END) AS step_4_task_completed,
        MAX(CASE WHEN e.event_name = 'paywall_viewed' THEN 1 ELSE 0 END) AS step_5_paywall,
        MAX(CASE WHEN e.event_name = 'subscription_started' THEN 1 ELSE 0 END) AS step_6_subscription
    FROM users u
    LEFT JOIN events e ON u.user_id = e.user_id
    GROUP BY u.user_id
)
SELECT
    SUM(step_1_signup) AS total_signups,
    SUM(step_2_onboarding) AS total_onboarding,
    ROUND(100.0 * SUM(step_2_onboarding) / SUM(step_1_signup), 2) AS pct_onboarding,
    SUM(step_3_task_created) AS total_task_created,
    ROUND(100.0 * SUM(step_3_task_created) / SUM(step_1_signup), 2) AS pct_task_created,
    SUM(step_4_task_completed) AS total_task_completed,
    ROUND(100.0 * SUM(step_4_task_completed) / SUM(step_1_signup), 2) AS pct_task_completed,
    SUM(step_5_paywall) AS total_paywall,
    ROUND(100.0 * SUM(step_5_paywall) / SUM(step_1_signup), 2) AS pct_paywall,
    SUM(step_6_subscription) AS total_subscriptions,
    ROUND(100.0 * SUM(step_6_subscription) / SUM(step_1_signup), 2) AS pct_conversion_pro
FROM user_funnel;


-- ----------------------------------------------------------------------------
-- 2. MATRIZ DE COORTE (Retenção D1, D7, D14, D30 por Mês de Cadastro)
-- ----------------------------------------------------------------------------
WITH user_activity_days AS (
    SELECT DISTINCT
        u.user_id,
        DATE_TRUNC('month', CAST(u.signup_at AS TIMESTAMP)) AS cohort_month,
        DATE_DIFF('day', CAST(u.signup_at AS DATE), CAST(e.event_timestamp AS DATE)) AS days_since_signup
    FROM users u
    JOIN events e ON u.user_id = e.user_id
    WHERE e.event_name IN ('task_created', 'task_completed', 'paywall_viewed', 'subscription_started')
)
SELECT
    cohort_month,
    COUNT(DISTINCT user_id) AS cohort_size,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN days_since_signup >= 1 THEN user_id END) / COUNT(DISTINCT user_id), 1) AS retention_d1_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN days_since_signup >= 7 THEN user_id END) / COUNT(DISTINCT user_id), 1) AS retention_d7_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN days_since_signup >= 14 THEN user_id END) / COUNT(DISTINCT user_id), 1) AS retention_d14_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN days_since_signup >= 30 THEN user_id END) / COUNT(DISTINCT user_id), 1) AS retention_d30_pct
FROM user_activity_days
GROUP BY cohort_month
ORDER BY cohort_month;


-- ----------------------------------------------------------------------------
-- 3. ANÁLISE DE LTV, RETENÇÃO D7 E CONVERSÃO POR CANAL E PLATAFORMA
-- ----------------------------------------------------------------------------
WITH user_metrics AS (
    SELECT
        u.user_id,
        u.acquisition_channel,
        u.platform,
        MAX(CASE WHEN DATE_DIFF('day', CAST(u.signup_at AS DATE), CAST(e.event_timestamp AS DATE)) >= 7 THEN 1 ELSE 0 END) AS retained_d7,
        MAX(CASE WHEN e.event_name = 'subscription_started' THEN 1 ELSE 0 END) AS is_pro,
        COALESCE(SUM(CASE WHEN e.event_name = 'subscription_started' THEN e.price_brl ELSE 0 END), 0) AS revenue_brl
    FROM users u
    LEFT JOIN events e ON u.user_id = e.user_id
    GROUP BY u.user_id, u.acquisition_channel, u.platform
)
SELECT
    acquisition_channel,
    platform,
    COUNT(*) AS users,
    ROUND(100.0 * AVG(retained_d7), 2) AS retention_d7_pct,
    ROUND(100.0 * AVG(is_pro), 2) AS conversion_pro_pct,
    ROUND(SUM(revenue_brl), 2) AS total_revenue_brl,
    ROUND(AVG(revenue_brl), 2) AS arpu_ltv_brl
FROM user_metrics
GROUP BY acquisition_channel, platform
ORDER BY conversion_pro_pct DESC, users DESC;


-- ----------------------------------------------------------------------------
-- 4. DESCOBERTA DO AHA! MOMENT (Primeiras 48h vs Retenção D30)
-- Critério Aha!: >= 3 tarefas com lembrete (has_reminder = true) E >= 1 conclusão em 48h
-- ----------------------------------------------------------------------------
WITH first_48h_behavior AS (
    SELECT
        u.user_id,
        COUNT(CASE WHEN e.event_name = 'task_created' AND e.has_reminder = TRUE
                    AND DATE_DIFF('hour', CAST(u.signup_at AS TIMESTAMP), CAST(e.event_timestamp AS TIMESTAMP)) <= 48
                   THEN 1 END) AS tasks_with_reminder_48h,
        COUNT(CASE WHEN e.event_name = 'task_completed'
                    AND DATE_DIFF('hour', CAST(u.signup_at AS TIMESTAMP), CAST(e.event_timestamp AS TIMESTAMP)) <= 48
                   THEN 1 END) AS tasks_completed_48h,
        MAX(CASE WHEN DATE_DIFF('day', CAST(u.signup_at AS DATE), CAST(e.event_timestamp AS DATE)) >= 30 THEN 1 ELSE 0 END) AS retained_d30
    FROM users u
    LEFT JOIN events e ON u.user_id = e.user_id
    GROUP BY u.user_id
),
segmented AS (
    SELECT
        user_id,
        CASE
            WHEN tasks_with_reminder_48h >= 3 AND tasks_completed_48h >= 1 THEN 'Aha! Moment (3+ tarefas c/ lembrete + 1 concluída em 48h)'
            ELSE 'Sem Aha! Moment (Tarefas soltas / sem lembrete)'
        END AS activation_segment,
        retained_d30
    FROM first_48h_behavior
)
SELECT
    activation_segment,
    COUNT(*) AS users,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_base,
    ROUND(100.0 * AVG(retained_d30), 2) AS retention_d30_pct
FROM segmented
GROUP BY activation_segment;


-- ----------------------------------------------------------------------------
-- 5. GARGALO NO PAYWALL (Abandono por Trigger Source)
-- ----------------------------------------------------------------------------
WITH paywall_users AS (
    SELECT
        e.user_id,
        e.trigger_source,
        MAX(CASE WHEN s.event_name = 'subscription_started' THEN 1 ELSE 0 END) AS converted
    FROM events e
    LEFT JOIN events s
        ON e.user_id = s.user_id AND s.event_name = 'subscription_started'
    WHERE e.event_name = 'paywall_viewed'
    GROUP BY e.user_id, e.trigger_source
)
SELECT
    trigger_source,
    COUNT(*) AS paywall_views,
    SUM(converted) AS subscriptions,
    ROUND(100.0 * (1 - AVG(converted)), 2) AS abandonment_rate_pct
FROM paywall_users
GROUP BY trigger_source
ORDER BY paywall_views DESC;
