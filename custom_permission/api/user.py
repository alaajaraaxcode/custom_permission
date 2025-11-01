import frappe

def validate(self, method):
	user_doc = self.get_doc_before_save()
	if user_doc:
		old_user_role = user_doc.user_role
		if old_user_role:
			generate_role_client_scripts(old_user_role, remove_user=self.name)

	user_role = self.user_role
	if user_role:
		generate_role_client_scripts(user_role, allow_user=self.name)

def generate_role_client_scripts(user_role_name, allow_user=None, remove_user=None):
	user_role_doc = frappe.get_doc("User Role", user_role_name)
	user_role_doc.generate_client_scripts(allow_user=allow_user, remove_user=remove_user)
