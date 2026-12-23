"""
01_data_generator.py
Gerador de dataset sintético para o Case de Portfólio: FlowTask (App de Produtividade).

Gera duas tabelas em `data/`:
- `users.csv`: 15.000 usuários com plataforma, canal de aquisição, data de cadastro e flags de comportamento.
- `events.csv`: ~150.000 eventos seguindo a taxonomia do Tracking Plan e embutindo os padrões
  de funil, retenção (D1/D7/D14/D30), Aha! Moment e monetização descritos no diagnóstico.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd


SEED = 42
N_USERS = 15_000
START_DATE = datetime(2026, 6, 1)
END_DATE = datetime(2026, 11, 30)


def generate_dataset(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)

    # ------------------------------------------------------------------
    # 1. Dimensão de Usuários (15.000 cadastros em 6 meses)
    # ------------------------------------------------------------------
    user_ids = [f"usr_{i:05d}" for i in range(1, N_USERS + 1)]
    total_days = (END_DATE - START_DATE).days
    signup_offsets = rng.integers(0, total_days, size=N_USERS)
    signup_hours = rng.integers(7, 23, size=N_USERS)
    signup_minutes = rng.integers(0, 60, size=N_USERS)

    signup_dates = [
        START_DATE + timedelta(days=int(d), hours=int(h), minutes=int(m))
        for d, h, m in zip(signup_offsets, signup_hours, signup_minutes)
    ]

    channels = rng.choice(
        ["TikTok", "Instagram Ads", "Orgânico", "Indicação"],
        size=N_USERS,
        p=[0.38, 0.27, 0.23, 0.12],
    )

    platforms = []
    for ch in channels:
        if ch == "TikTok":
            platforms.append(rng.choice(["iOS", "Android", "Web"], p=[0.42, 0.50, 0.08]))
        elif ch == "Instagram Ads":
            platforms.append(rng.choice(["iOS", "Android", "Web"], p=[0.45, 0.43, 0.12]))
        elif ch == "Orgânico":
            platforms.append(rng.choice(["iOS", "Android", "Web"], p=[0.30, 0.35, 0.35]))
        else:  # Indicação
            platforms.append(rng.choice(["iOS", "Android", "Web"], p=[0.35, 0.35, 0.30]))

    users_df = pd.DataFrame(
        {
            "user_id": user_ids,
            "signup_at": signup_dates,
            "platform": platforms,
            "acquisition_channel": channels,
        }
    )

    # ------------------------------------------------------------------
    # 2. Geração de Eventos com Probabilidades Calibradas
    # ------------------------------------------------------------------
    events: list[dict] = []

    def add_event(
        user_id: str,
        event_name: str,
        ts: datetime,
        props: dict | None = None,
    ) -> None:
        row = {
            "event_id": f"evt_{len(events) + 1:07d}",
            "user_id": user_id,
            "event_name": event_name,
            "event_timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "platform": None,
            "acquisition_channel": None,
            "goal_selected": None,
            "time_spent_sec": None,
            "has_due_date": None,
            "has_reminder": None,
            "used_template": None,
            "days_since_signup": None,
            "trigger_source": None,
            "plan_type": None,
            "price_brl": None,
        }
        if props:
            row.update(props)
        events.append(row)

    for row in users_df.itertuples(index=False):
        uid = row.user_id
        signup_ts = row.signup_at
        plat = row.platform
        chan = row.acquisition_channel

        # 1) user_signed_up (100% = 15.000)
        add_event(
            uid,
            "user_signed_up",
            signup_ts,
            {"platform": plat, "acquisition_channel": chan},
        )

        # 2) onboarding_completed (78% = ~11.700)
        p_onboard = 0.72 if chan == "TikTok" else 0.82
        if rng.random() > p_onboard:
            continue

        goal = rng.choice(["Trabalho", "Estudos", "Pessoal"], p=[0.42, 0.30, 0.28])
        onboard_sec = int(rng.integers(25, 180))
        onboard_ts = signup_ts + timedelta(seconds=onboard_sec)
        add_event(
            uid,
            "onboarding_completed",
            onboard_ts,
            {"goal_selected": goal, "time_spent_sec": onboard_sec},
        )

        # 3) task_created (52% do total = ~7.800; ~66.7% dos que completaram onboarding)
        # Primeiro grande vazamento: 26% do total terminam onboarding e caem na tela em branco
        p_first_task = 0.58 if chan == "TikTok" else 0.71
        if rng.random() > p_first_task:
            continue

        # Define se o usuário atinge o Aha! Moment nas primeiras 48h (~22% do total, ~42% dos que criam tarefa)
        # Web tem maior propensão a configurar fluxo completo
        aha_prob = 0.52 if plat == "Web" else (0.34 if chan == "TikTok" else 0.43)
        is_aha = rng.random() < aha_prob

        n_initial_tasks = int(rng.integers(3, 6)) if is_aha else int(rng.integers(1, 3))
        for t_idx in range(n_initial_tasks):
            t_ts = onboard_ts + timedelta(minutes=int(rng.integers(2, 1800)))
            has_due = bool(is_aha or (rng.random() < 0.35))
            has_rem = bool(is_aha or (rng.random() < 0.15))
            used_tpl = bool(rng.random() < 0.18)
            add_event(
                uid,
                "task_created",
                t_ts,
                {
                    "has_due_date": has_due,
                    "has_reminder": has_rem,
                    "used_template": used_tpl,
                },
            )

        # 4) task_completed (38% do total = ~5.700; ~73% dos que criaram tarefa)
        p_complete = 0.96 if is_aha else 0.56
        completed_first = rng.random() < p_complete
        if completed_first:
            comp_ts = onboard_ts + timedelta(hours=int(rng.integers(1, 44)))
            add_event(
                uid,
                "task_completed",
                comp_ts,
                {"days_since_signup": int((comp_ts - signup_ts).days)},
            )

        # 5) Retenção ao longo de 30 dias (gera volume de ~150k eventos e curvas D1/D7/D14/D30)
        # Aha! Moment -> 46% D30; Sem Aha! -> 8% D30; TikTok tem D7 ~12%
        if is_aha and completed_first:
            p_d7 = 0.68
            p_d30 = 0.46
        elif chan == "TikTok":
            p_d7 = 0.12
            p_d30 = 0.04
        else:
            p_d7 = 0.24
            p_d30 = 0.08

        active_d7 = rng.random() < p_d7
        active_d30 = rng.random() < p_d30

        # Simula uso contínuo (tarefas criadas e concluídas)
        max_day = 30 if active_d30 else (14 if active_d7 and rng.random() < 0.55 else (7 if active_d7 else 2))
        n_extra_days = int(rng.integers(4, 16)) if active_d30 else (int(rng.integers(2, 6)) if active_d7 else int(rng.integers(0, 2)))

        if max_day > 1 and n_extra_days > 0:
            active_days = sorted(rng.choice(range(1, max_day + 1), size=min(n_extra_days, max_day), replace=False))
            for d in active_days:
                day_ts = signup_ts + timedelta(days=int(d), hours=int(rng.integers(8, 21)))
                n_day_tasks = int(rng.integers(1, 4))
                for _ in range(n_day_tasks):
                    add_event(
                        uid,
                        "task_created",
                        day_ts,
                        {
                            "has_due_date": bool(rng.random() < (0.8 if is_aha else 0.35)),
                            "has_reminder": bool(rng.random() < (0.75 if is_aha else 0.20)),
                            "used_template": bool(rng.random() < 0.12),
                        },
                    )
                    if rng.random() < 0.72:
                        add_event(
                            uid,
                            "task_completed",
                            day_ts + timedelta(minutes=int(rng.integers(10, 240))),
                            {"days_since_signup": int(d)},
                        )

        # 6) paywall_viewed (18% do total = ~2.700; ~35% dos que criaram tarefa)
        p_paywall = 0.55 if (is_aha or plat == "Web") else 0.22
        if rng.random() < p_paywall:
            trigger = rng.choice(
                ["Lembrete recorrente", "Limite de projetos", "Banner"],
                p=[0.52, 0.30, 0.18],
            )
            pw_day = int(rng.integers(1, max(2, max_day)))
            pw_ts = signup_ts + timedelta(days=pw_day, hours=int(rng.integers(9, 20)))
            add_event(uid, "paywall_viewed", pw_ts, {"trigger_source": trigger})

            # 7) subscription_started (2,4% do total = ~360)
            # Web converte 2,5x mais que Mobile; Lembrete recorrente tem ~70% de abandono
            base_conv = 0.11 if trigger == "Lembrete recorrente" else 0.15
            if plat == "Web":
                conv_prob = base_conv * 2.5
            else:
                conv_prob = base_conv

            if rng.random() < conv_prob:
                plan = rng.choice(["Anual", "Mensal"], p=[0.62, 0.38])
                price = 149.90 if plan == "Anual" else 19.90
                sub_ts = pw_ts + timedelta(minutes=int(rng.integers(1, 25)))
                add_event(
                    uid,
                    "subscription_started",
                    sub_ts,
                    {"plan_type": plan, "price_brl": price},
                )

    events_df = pd.DataFrame(events)
    return users_df, events_df


def main() -> None:
    os.makedirs("data", exist_ok=True)
    users_df, events_df = generate_dataset()
    users_df.to_csv("data/users.csv", index=False)
    events_df.to_csv("data/events.csv", index=False)

    print(f"Gerado data/users.csv: {len(users_df):,} usuários")
    print(f"Gerado data/events.csv: {len(events_df):,} eventos")
    print("\nResumo do Funil:")
    for evt in [
        "user_signed_up",
        "onboarding_completed",
        "task_created",
        "task_completed",
        "paywall_viewed",
        "subscription_started",
    ]:
        n_u = events_df.loc[events_df["event_name"] == evt, "user_id"].nunique()
        print(f"  {evt:22s}: {n_u:6,d} ({n_u / len(users_df) * 100:5.1f}%)")


if __name__ == "__main__":
    main()
