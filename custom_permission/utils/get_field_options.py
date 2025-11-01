import frappe


@frappe.whitelist()
def get_field_options(ref_doctype, field_name):
	meta = frappe.get_meta(ref_doctype)
	field_def = next((df for df in meta.fields if df.fieldname == field_name), None)
	if not field_def:
		return []

	if field_def.fieldtype == "Select" and field_def.options:
		return field_def.options.split("\n")

	return []
