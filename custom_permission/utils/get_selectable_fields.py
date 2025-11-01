import frappe


@frappe.whitelist()
def get_selectable_fields(ref_doctype):
	meta = frappe.get_meta(ref_doctype)
	selectable_types = ["Select"]
	selectable_fields = [
		df.fieldname for df in meta.fields if df.fieldtype in selectable_types
	]
	return selectable_fields
