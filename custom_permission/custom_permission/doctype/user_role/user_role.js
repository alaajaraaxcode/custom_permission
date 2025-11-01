// Copyright (c) 2024, husam hammad and contributors
// For license information, please see license.txt

// frappe.ui.form.on("User Role", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on('Field Permission Rule', {
    ref_doctype: function(frm, cdt, cdn) {
        const child_row = frappe.get_doc(cdt, cdn);

        if (child_row.ref_doctype) {
            frappe.call({
                method: "custom_permission.utils.get_selectable_fields.get_selectable_fields",
                args: {
                    ref_doctype: child_row.ref_doctype
                },
                callback: function(r) {
                    if (r.message) {
                        frm.fields_dict['field_permissions'].grid.update_docfield_property(
                            'field_name',
                            'options',
                            r.message.join('\n')
                        );
                        frm.refresh_field('field_permissions');
                    }
                }
            });
        }
    },
    field_name: function(frm, cdt, cdn) {
        const child_row = frappe.get_doc(cdt, cdn);
        if (child_row.ref_doctype && child_row.field_name) {
            frappe.call({
                method: "custom_permission.utils.get_field_options.get_field_options",
                args: {
                    ref_doctype: child_row.ref_doctype,
                    field_name: child_row.field_name
                },
                callback: function(r) {
                    if (r.message) {
                        let options_text = r.message.join(', ').trim();
                        frm.fields_dict['field_permissions'].grid.update_docfield_property(
                            'value',
                            'description',
                            `Suggested values: ${options_text}`
                        );
                        frm.refresh_field('field_permissions');
                    }
                }
            });
        }
    }
});