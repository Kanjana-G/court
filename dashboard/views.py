from django.shortcuts import render
from .models import Case
import pandas as pd
import matplotlib.pyplot as plt
import os
from django.conf import settings


def index(request):
    return render(request, "index.html")


def dashboard_view(request):
    cases = Case.objects.all().values()
    df = pd.DataFrame(cases)

    # If no data
    if df.empty:
        return render(request, "dashboard.html", {
            "pending_cases": 0,
            "insights": ["No data available"],
            "courts": [],
            "selected_court": None
        })

    # Convert dates
    df['filing_date'] = pd.to_datetime(df['filing_date'])
    df['disposal_date'] = pd.to_datetime(df['disposal_date'])

    # Calculate delay
    df['delay_days'] = (df['disposal_date'] - df['filing_date']).dt.days

    # 🎯 GET FILTER FROM USER
    selected_court = request.GET.get('court')

    # 🎯 FILTER DATA
    if selected_court:
        df = df[df['court'] == selected_court]

    # Pending cases
    pending_cases = df['disposal_date'].isnull().sum()

    # Dropdown list
    courts = Case.objects.values_list('court', flat=True).distinct()

    # Static folder
    img_path = os.path.join(settings.BASE_DIR, 'static')
    if not os.path.exists(img_path):
        os.makedirs(img_path)

    # -------------------------
    # 1. CASE TREND
    # -------------------------
    df['year'] = df['filing_date'].dt.year
    trend = df.groupby('year').size()

    if not trend.empty:
        plt.figure()
        trend.plot()
        plt.title("Case Trends")
        plt.savefig(os.path.join(img_path, 'trend.png'))
        plt.close()

    # -------------------------
    # 2. BACKLOG
    # -------------------------
    backlog = df[df['disposal_date'].isnull()]
    backlog_count = backlog['court'].value_counts()

    if not backlog_count.empty:
        plt.figure()
        backlog_count.plot(kind='bar')
        plt.title("Backlog by Court")
        plt.savefig(os.path.join(img_path, 'backlog.png'))
        plt.close()

    # -------------------------
    # 3. DELAY
    # -------------------------
    delay_data = df.dropna(subset=['delay_days'])
    avg_delay = delay_data.groupby('court')['delay_days'].mean()

    if not avg_delay.empty:
        plt.figure()
        avg_delay.plot(kind='bar')
        plt.title("Average Delay")
        plt.savefig(os.path.join(img_path, 'delay.png'))
        plt.close()

    # -------------------------
    # 4. CASE TYPE
    # -------------------------
    types = df['case_type'].value_counts()

    if not types.empty:
        plt.figure()
        types.plot(kind='pie', autopct='%1.1f%%')
        plt.title("Case Type Distribution")
        plt.savefig(os.path.join(img_path, 'type.png'))
        plt.close()

    # -------------------------
    # 5. INSIGHTS
    # -------------------------
    insights = []

    if not backlog_count.empty:
        insights.append(f"Highest backlog in {backlog_count.idxmax()}")

    if not avg_delay.empty:
        insights.append(f"Maximum delay in {avg_delay.idxmax()}")

    if not types.empty:
        insights.append(f"Most common case type is {types.idxmax()}")

    if not insights:
        insights.append("Not enough data to generate insights")

    return render(request, "dashboard.html", {
        "pending_cases": pending_cases,
        "insights": insights,
        "courts": courts,
        "selected_court": selected_court
    })