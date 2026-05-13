from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def require_permission(check_func, redirect_to=None):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            allowed = check_func(request.user, *args, **kwargs)

            if not allowed:
                messages.error(
                    request,
                    "❌ Nie masz uprawnień do wykonania tej akcji."
                )

                referer = request.META.get("HTTP_REFERER")

                if referer:
                    return redirect(referer)

                return redirect(redirect_to or "regulation_home")

            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

from functools import wraps
from django.http import HttpResponseForbidden


from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages





def require_permission_or_403(check_func, message="Insufficient permissions"):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not check_func(request.user, *args, **kwargs):
                messages.error(request, message)
                return redirect(request.META.get("HTTP_REFERER", "/"))
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
