from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdministratorOrReadOnly(BasePermission):
    """
    Everyone can view the employee catalogue.
    Only administrators can create, update, or delete employees.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        user = request.user

        return user.is_authenticated and (
            user.is_superuser or user.system_role == "ADMINISTRATOR"
        )


class IsSupervisorOrAdministrator(BasePermission):
    """
    Only supervisors and administrators can move employees.
    """

    def has_permission(self, request, view):
        user = request.user

        return user.is_authenticated and (
            user.is_superuser
            or user.system_role
            in {
                "SUPERVISOR",
                "ADMINISTRATOR",
            }
        )
