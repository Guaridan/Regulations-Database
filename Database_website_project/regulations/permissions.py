def is_admin(user):
    return user.is_authenticated and user.groups.filter(name="Admin").exists()


def is_moderator(user):
    return user.is_authenticated and user.groups.filter(name="Moderator").exists()

def can_add_regulation(user, *args, **kwargs):
    return user.has_perm("regulations.add_regulation")


def can_edit_regulation(user, regulation=None):
    if not user.is_authenticated:
        return False

    if is_admin(user):
        return True

    if is_moderator(user):
        return True

    if regulation:
        return regulation.added_by == user

    return False

def can_export_csv(user, *args, **kwargs):
    return user.has_perm("regulations.view_regulation")

def can_import_csv(user, *args, **kwargs):
    return user.has_perm("regulations.add_regulation")



def can_delete_regulation(user, *args, **kwargs):
    return user.has_perm("regulations.delete_regulation")



def can_view_audit_logs(user, *args, **kwargs):
    return user.has_perm("regulations.view_auditlog")

