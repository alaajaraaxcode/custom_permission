import frappe


def get_user_role(user):
	return frappe.db.get_value("User", user, "user_role")


def get_role_document(user_role):
	return frappe.get_doc("User Role", user_role)


def get_allowed_users(role_doc):
	return [user_data["name"] for user_data in role_doc.get_users_with_role()]


def get_permission_query_conditions(user, doctype):
	if not user:
		user = frappe.session.user		

	user_role = get_user_role(user)

	if user_role:
		role_doc = get_role_document(user_role)
		allowed_users = get_allowed_users(role_doc)
		conditions = []

		if user in allowed_users:
			for permission in role_doc.field_permissions:
				ref_doctype = permission.ref_doctype
				field_name = permission.field_name
				if ref_doctype == doctype:
					if frappe.get_meta(ref_doctype).has_field(field_name):
						values = [value.strip() for value in permission.value.split(",")]
						value_conditions = ", ".join([f"'{value}'" for value in values])
						conditions.append(f"`tab{ref_doctype}`.`{field_name}` IN ({value_conditions})")
					else:
						frappe.msgprint(
							f"Warning: Field '{field_name}' does not exist in '{ref_doctype}'"
						)

		return " AND ".join(conditions) if conditions else ""

	return ""


def has_permission(doc, ptype="read", user=None):
	if not user:
		user = frappe.session.user

	user_role = get_user_role(user)

	if user_role:
		role_doc = get_role_document(user_role)
		allowed_users = get_allowed_users(role_doc)

		if user in allowed_users:

			for permission in role_doc.field_permissions:
				ref_doctype = permission.ref_doctype
				field_name = permission.field_name
				allowed_values = [value.strip() for value in permission.value.split(",")]

				if ref_doctype == doc.doctype:

					if hasattr(doc, field_name):
						doc_value = getattr(doc, field_name)
						if doc_value in allowed_values:
							return True
						else:
							return False
					else:
						return False
		return None
	return None
