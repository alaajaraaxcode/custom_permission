# Copyright (c) 2024, husam hammad and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class UserRole(Document):
	def on_update(self):
		self.generate_client_scripts()

	def get_users_with_role(self):
		return frappe.get_all("User", filters={"user_role": self.name}, fields=["name"])

	def generate_client_scripts(self, allow_user=None, remove_user=None):

			allowed_users = [user["name"] for user in self.get_users_with_role()]
			if allow_user and allow_user not in allowed_users:
				allowed_users.append(allow_user)

			if remove_user and remove_user in allowed_users:
				allowed_users.remove(remove_user)

			allowed_users_js_array = "[{}]".format(
				", ".join(['"{}"'.format(user) for user in allowed_users])
			)
			custom_js_script = """
					frappe.ui.form.on('%s', {
						refresh: function(frm) {
							const allowed_users = %s;
							if (allowed_users.includes(frappe.session.user)){
								set_field_options('%s', %s);
							}
						}
					});
					"""
			for permission in self.field_permissions:
				ref_doctype = permission.ref_doctype
				field_name = permission.field_name
				options = [option.strip() for option in permission.value.split(",")]
				options_js_array = "[{}]".format(
					", ".join(['"{}"'.format(option) for option in options])
				)
				script_content = custom_js_script % (
					ref_doctype,
					allowed_users_js_array,
					field_name,
					options_js_array,
				)
				self.create_or_update_client_script(ref_doctype, script_content)

	def create_or_update_client_script(self, ref_doctype, script_content):
		client_script_name = f"User Role Client Script - {self.name} - {ref_doctype}"
		client_script = frappe.db.exists("Client Script", client_script_name)

		if client_script:
			doc = frappe.get_doc("Client Script", client_script)
			doc.script = script_content
			doc.enabled = 1
			doc.save(ignore_permissions=True)
		else:
			frappe.get_doc(
				{
					"doctype": "Client Script",
					"name": client_script_name,
					"dt": ref_doctype,
					"view": "Form",
					"enabled": 1,
					"script": script_content,
				}
			).insert(ignore_permissions=True)
