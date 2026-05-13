from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django_countries import countries
from django.http import HttpResponse, JsonResponse
from django.urls import reverse

import csv
import io



from .models import Regulation, AuditLog
from .forms import RegulationForm
from .constants import REGION_COLORS
from .decorators import require_permission, require_permission_or_403
from .permissions import (
    can_add_regulation,
    can_edit_regulation,
    can_delete_regulation,
    can_view_audit_logs,
    can_export_csv,
    can_import_csv,
)


REGION_COLORS = {
    "EU": "#355070",
    "NA": "#6d597a",
    "SA": "#b56576",
    "AS": "#e56b6f",
    "AF": "#eaac8b",
    "OC": "#E88C7D",
}

from django.db.models import Count
from django.utils import timezone
from .constants import REGION_COLORS

@login_required
def regulation_home(request):
    total_count = Regulation.objects.count()
    active_count = Regulation.objects.filter(is_active=True).count()
    my_count = Regulation.objects.filter(added_by=request.user).count()

    region_stats = Regulation.objects.filter(is_active=True).values('region').annotate(count=Count('id'))
    chart_labels = []
    chart_data = []
    chart_colors = []

    REGION_NAMES = dict(Regulation.REGION_CHOICES)

    for stat in region_stats:
        code = stat['region']
        chart_labels.append(REGION_NAMES.get(code, code))
        chart_data.append(stat['count'])
        chart_colors.append(REGION_COLORS.get(code, '#ccc'))

    today = timezone.now().date()
    upcoming_regulations = Regulation.objects.filter(
        is_active=True,
        effective_date__gte=today
    ).order_by('effective_date')[:5]

    context = {
        "total_count": total_count,
        "active_count": active_count,
        "my_count": my_count,
        "upcoming_regulations": upcoming_regulations,
        "chart_labels": chart_labels,
        "chart_data": chart_data,
        "chart_colors": chart_colors,
    }

    return render(request, "regulations/home.html", context)


def regulations_queryset_from_request(request):
    qs = Regulation.objects.all()

    q = request.GET.get("q")
    status = request.GET.get("status")
    impl_status = request.GET.get("impl_status")
    relevant = request.GET.get("relevant")
    country = request.GET.get("country")
    region = request.GET.get("region")
    person = request.GET.get("person")
    type_ = request.GET.get("type")
    sort = request.GET.get("sort")

    if q:
        qs = qs.filter(title__icontains=q)

    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)

    if impl_status:
        qs = qs.filter(implementation_status=impl_status)

    if relevant == "yes":
        qs = qs.filter(is_relevant=True)
    elif relevant == "no":
        qs = qs.filter(is_relevant=False)

    if region:
        qs = qs.filter(region=region)

    if country:
        qs = qs.filter(country=country)

    if person:
        qs = qs.filter(responsible_person__icontains=person)

    if type_:
        qs = qs.filter(type__icontains=type_)

    allowed_sorts = {
        "title": "title", "-title": "-title",
        "effective_date": "effective_date", "-effective_date": "-effective_date",
        "last_legal_update": "last_legal_update", "-last_legal_update": "-last_legal_update",
        "implementation_status": "implementation_status", "-implementation_status": "-implementation_status",
        "is_relevant": "is_relevant", "-is_relevant": "-is_relevant",
        "is_active": "is_active", "-is_active": "-is_active",
        "country": "country", "-country": "-country",
    }

    if sort in allowed_sorts:
        qs = qs.order_by(allowed_sorts[sort])
    else:
        qs = qs.order_by("-id")

    return qs


@login_required
def regulation_list(request):
    regulations = regulations_queryset_from_request(request)

    search_params = request.GET.copy()
    search_params.pop("sort", None)
    search_params.pop("page", None)

    return render(
        request,
        "regulations/regulation_list.html",
        {
            "regulations": regulations,
            "countries": list(countries),
            "search_params": search_params.urlencode(),
        },
    )

@login_required
@require_permission(can_add_regulation)
def add_regulation(request):
    if request.method == "POST":
        form = RegulationForm(request.POST)
        if form.is_valid():
            reg = form.save(commit=False)
            reg.added_by = request.user
            reg.save()

            AuditLog.objects.create(
                user=request.user,
                regulation_title=reg.title,
                action="create",
            )

            messages.success(request, "✅ Regulation has been added successfully")
            return redirect("regulation_list")
    else:
        form = RegulationForm()

    return render(request, "regulations/add_regulation.html", {"form": form})

@login_required
def regulation_detail(request, id):
    regulation = get_object_or_404(Regulation, id=id)
    return render(
        request,
        "regulations/regulation_detail.html",
        {"regulation": regulation},
    )

@login_required
@require_permission(
    lambda user, id: can_edit_regulation(user, get_object_or_404(Regulation, id=id)),
    redirect_to="regulation_list",
)
def edit_regulation(request, id):
    regulation = get_object_or_404(Regulation, id=id)

    if request.method == "POST":
        form = RegulationForm(request.POST, instance=regulation)
        if form.is_valid():
            form.save()

            AuditLog.objects.create(
                user=request.user,
                regulation_title=regulation.title,
                action="edit",
            )

            messages.success(request, "✏️ Regulation has been updated successfully")
            return redirect("regulation_detail", id=id)
    else:
        form = RegulationForm(instance=regulation)

    return render(
        request,
        "regulations/edit_regulation.html",
        {"form": form, "regulation": regulation},
    )

@login_required
@require_permission(can_delete_regulation, redirect_to="regulation_list")
def delete_regulation(request, id):
    regulation = get_object_or_404(Regulation, id=id)

    if request.method == "POST":
        AuditLog.objects.create(
            user=request.user,
            regulation_title=regulation.title,
            action="delete",
        )

        regulation.delete()
        messages.success(request, "🗑️ Regulation has been deleted successfully")
        return redirect("regulation_list")

    return render(
        request,
        "regulations/delete_regulation.html",
        {"regulation": regulation},
    )

@login_required
@require_permission_or_403(can_view_audit_logs)
def regulation_logs(request, id):
    regulation = get_object_or_404(Regulation, id=id)

    logs = AuditLog.objects.filter(
        regulation_title=regulation.title
    ).order_by("-timestamp")

    return render(
        request,
        "regulations/regulation_logs.html",
        {
            "regulation": regulation,
            "logs": logs,
        },
    )

@login_required
@require_permission_or_403(can_view_audit_logs)
def audit_logs(request):
    logs = AuditLog.objects.select_related("user").order_by("-timestamp")

    title_to_id = {
        r.title: r.id
        for r in Regulation.objects.all()
    }

    paginator = Paginator(logs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "regulations/audit_logs.html",
        {
            "page_obj": page_obj,
            "title_to_id": title_to_id,
        },
    )





@login_required
@require_permission_or_403(can_export_csv)
def export_regulations_csv(request):
    response = HttpResponse(
        content_type="text/csv; charset=utf-8"
    )
    response["Content-Disposition"] = 'attachment; filename="regulations.csv"'

    writer = csv.writer(
        response,
        delimiter=",",
        quotechar='"',
        quoting=csv.QUOTE_ALL,
        lineterminator="\n"
    )

    writer.writerow([
        "title",
        "short",
        "type",
        "description",
        "action_required",
        "region",
        "country",
        "effective_date",
        "last_legal_update",
        "responsible_person",
        "implementation_status",
        "is_relevant",
        "is_active",
        "url",
    ])

    for reg in regulations_queryset_from_request(request):
        writer.writerow([
            reg.title or "",
            reg.short or "",
            reg.type or "",
            (reg.description or "").replace("\r\n", "\n"),
            (reg.action_required or "").replace("\r\n", "\n"),
            reg.region or "",
            reg.country.code if reg.country else "",
            reg.effective_date.isoformat() if reg.effective_date else "",
            reg.last_legal_update.isoformat() if reg.last_legal_update else "",
            reg.responsible_person or "",
            reg.implementation_status or "todo",
            "1" if reg.is_relevant else "0",
            "1" if reg.is_active else "0",
            reg.url or "",
        ])

    return response


@login_required
@require_permission(can_import_csv)
@require_permission(can_add_regulation)
def import_regulations_csv(request):
    if request.method == "POST":
        try:
            csv_file = request.FILES["csv_file"]

            if not csv_file.name.endswith(".csv"):
                raise ValueError("File must have .csv extension")

            decoded = csv_file.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(decoded))

            REQUIRED_COLUMNS = [
                "title", "short", "type", "description", 
                "action_required",
                "region", "country", 
                "effective_date", "last_legal_update",
                "responsible_person", 
                "implementation_status",
                "is_relevant",
                "is_active", "url",
            ]

            if reader.fieldnames != REQUIRED_COLUMNS:
                missing = set(REQUIRED_COLUMNS) - set(reader.fieldnames or [])
                if missing:
                    raise ValueError(f"Missing columns in CSV file: {', '.join(missing)}")

            created = 0

            for line_no, row in enumerate(reader, start=2):
                if not row["title"].strip():
                    continue

                last_update = row.get("last_legal_update", "").strip()
                if not last_update:
                    last_update = None
                
                is_rel = row.get("is_relevant", "1").strip() in ("1", "true", "True", "yes")
                is_act = row.get("is_active", "1").strip() in ("1", "true", "True", "yes")

                Regulation.objects.create(
                    title=row["title"].strip(),
                    short=row["short"].strip(),
                    type=row["type"].strip(),
                    description=row["description"],
                    action_required=row.get("action_required", ""),
                    region=row["region"].strip(),
                    country=row["country"].strip(),
                    effective_date=row["effective_date"],
                    last_legal_update=last_update,
                    responsible_person=row["responsible_person"].strip(),
                    implementation_status=row.get("implementation_status", "todo"),
                    is_relevant=is_rel,
                    is_active=is_act,
                    url=row["url"].strip(),
                    added_by=request.user,
                )
                created += 1

            AuditLog.objects.create(
                user=request.user,
                regulation_title=f"CSV IMPORT ({created} items)",
                action="import",
            )

            messages.success(request, f"✅ Successfully imported {created} regulations!")
            return redirect("regulation_list")

        except Exception as e:
            messages.error(request, f"❌ Import error: {e}")

    return render(request, "regulations/import_csv.html")
@login_required
def regulation_calendar_events(request):
    events = []
    for reg in Regulation.objects.filter(is_active=True):
        events.append({
            "title": reg.title,
            "start": reg.effective_date.isoformat(),
            "url": reverse("regulation_detail", args=[reg.id]),
            "color": REGION_COLORS.get(reg.region, "#3788d8"),
        })
    return JsonResponse(events, safe=False)

@login_required
def calendar_view(request):
    region_names = dict(Regulation.REGION_CHOICES)
    
    legend_data = []
    
    for code, color in REGION_COLORS.items():
        full_name = region_names.get(code, code)
        legend_data.append({
            'label': full_name,
            'color': color
        })

    context = {
        'legend_data': legend_data
    }
    
    return render(request, "regulations/calendar.html", context)