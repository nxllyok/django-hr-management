from datetime import date

import django_filters

from .models import Employee


def date_years_ago(years):
    today = date.today()

    try:
        return today.replace(year=today.year - years)
    except ValueError:
        return today.replace(
            year=today.year - years,
            day=28,
        )


class EmployeeFilter(django_filters.FilterSet):
    skill = django_filters.NumberFilter(
        field_name="skills__id",
        distinct=True,
        label="ID навыка",
    )

    experience_min = django_filters.NumberFilter(
        method="filter_experience_min",
        label="Минимальный стаж в годах",
    )

    experience_max = django_filters.NumberFilter(
        method="filter_experience_max",
        label="Максимальный стаж в годах",
    )

    class Meta:
        model = Employee
        fields = [
            "position",
            "gender",
        ]

    def filter_experience_min(self, queryset, name, value):
        years = max(0, int(value))
        earliest_date = date_years_ago(years)

        return queryset.filter(hire_date__lte=earliest_date)

    def filter_experience_max(self, queryset, name, value):
        years = max(0, int(value))
        latest_date = date_years_ago(years)

        return queryset.filter(hire_date__gte=latest_date)
