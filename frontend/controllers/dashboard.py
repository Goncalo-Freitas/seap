from django.http import JsonResponse
from django.db.models import Count
from django.utils import timezone
from django.db.models.functions import TruncWeek
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import cache_page

# Importa o modelo Notification do caminho real
from backend.entities.concrect.notification import Notification


@cache_page(30)  # cache de 30 segundos
@login_required
def data_api(request):
    """
    API JSON para o dashboard.
    Retorna KPIs, alertas recentes, distribuição por doença e tendência semanal.
    Adaptado para o modelo Notification definido em backend/entities/concrect/notification.py
    """
    today = timezone.localdate()
    qs = Notification.objects.all()

    # --- KPIs ---
    casos_hoje = qs.filter(notificationDate=today).count()
    total_mes = qs.filter(notificationDate__month=today.month).count()

    # Baseado nos choices de classification
    confirmados = qs.filter(classification="CONFIRMED").count()
    pendentes = qs.filter(classification="PENDING").count()
    cancelados = qs.filter(classification="CANCELLED").count()
    concluidos = qs.filter(classification="COMPLETED").count()

    # --- Últimos alertas ---
    alerts_qs = qs.select_related("sickness", "institution").order_by("-notificationDate")[:8]

    alertas = []
    for n in alerts_qs:
        n_date = n.notificationDate.strftime("%d/%m/%Y") if n.notificationDate else ""
        doenca = str(n.sickness) if n.sickness else ""
        casos = getattr(n, "numberOfVaccines", 1) or 1
        local = str(n.institution) if n.institution else ""
        alertas.append({
            "data": n_date,
            "doenca": doenca,
            "casos": casos,
            "local": local
        })

    # --- Distribuição por doença ---
    dist_qs = qs.values("sickness__name").annotate(total=Count("id")).order_by("-total")[:12]
    distribuicao = [{"doenca": d.get("sickness__name") or "Desconhecida", "total": d["total"]} for d in dist_qs]

    # --- Tendência semanal (últimas 8 semanas) ---
    tendencia = []
    start = today - timezone.timedelta(weeks=8)
    trend_qs = (
        qs.filter(notificationDate__gte=start)
        .annotate(semana=TruncWeek("notificationDate"))
        .values("semana")
        .annotate(total=Count("id"))
        .order_by("semana")
    )
    for t in trend_qs:
        semana = t.get("semana")
        semana_str = semana.strftime("%d/%m") if semana else ""
        tendencia.append({"semana": semana_str, "total": t.get("total", 0)})

    # --- Resposta JSON ---
    return JsonResponse(
        {
            "kpis": {
                "casos_hoje": casos_hoje,
                "confirmados": confirmados,
                "pendentes": pendentes,
                "cancelados": cancelados,
                "concluidos": concluidos,
                "total_mes": total_mes,
            },
            "alertas": alertas,
            "distribuicao": distribuicao,
            "tendencia": tendencia,
        }
    )
