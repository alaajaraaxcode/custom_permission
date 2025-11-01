frappe.ui.form.on('Sales Invoice', {
    naming_series: function (frm) {
        update_branch_details_and_tables(frm);
    },
    onload_post_render: function (frm) {
        if (frm.doc.docstatus == 0){
        update_branch_details_and_tables(frm);
        }
    }

});

function update_branch_details_and_tables(frm) {
    if (frm.doc.naming_series) {
        let branch_code = extract_branch_code(frm.doc.naming_series);
        if (branch_code) {
            console.log(`Extracted Branch Code: ${branch_code}`);
            
            let branch_name = branch_code === "AUH" ? "Abu Dhabi"
                : branch_code === "AIN" ? "Al Ain"
                : branch_code === "FUJ" ? "Fujairah"
                : null;

            if (branch_name) {
                frappe.db.get_value('Branch Linked', { branch: branch_name }, ['branch', 'warehouse', 'cost_center', 'income_account'])
                    .then(r => {
                        let branch_data = r.message;
                        if (branch_data) {
                            // Update main form fields if they exist
                            if (frm.fields_dict.branch) frm.set_value('branch', branch_data.branch);
                            if (frm.fields_dict.warehouse) frm.set_value('warehouse', branch_data.warehouse);
                            if (frm.fields_dict.set_warehouse) frm.set_value('set_warehouse', branch_data.warehouse);
                            if (frm.fields_dict.cost_center) frm.set_value('cost_center', branch_data.cost_center);
                            if (frm.fields_dict.income_account) frm.set_value('income_account', branch_data.income_account);

                            // Update related fields in tables
                            update_related_fields_in_tables(frm, branch_data);
                        }
                    });
            }
        } else {
            console.log("Branch code could not be extracted from naming series.");
        }
    }
}

function update_related_fields_in_tables(frm, defaults = {}) {
    const default_cost_center = defaults.cost_center || frm.doc.cost_center;
    const default_warehouse = defaults.warehouse || frm.doc.warehouse;
    const default_income_account = defaults.income_account || frm.doc.income_account;
    const default_branch = defaults.branch || frm.doc.branch;

    // Update fields in Items Table
    frm.doc.items.forEach(row => {
        // Update cost center if not set
        if (default_cost_center) {
            frappe.model.set_value(row.doctype, row.name, 'cost_center', default_cost_center);
        }
        // Update warehouse if not set
        if (default_warehouse) {
            frappe.model.set_value(row.doctype, row.name, 'warehouse', default_warehouse);
            frappe.model.set_value(row.doctype, row.name, 'set_warehouse', default_warehouse);
        }
        // Update income account if not set
        if (default_income_account) {
            frappe.model.set_value(row.doctype, row.name, 'income_account', default_income_account);
        }
    });

    // Update fields in VAT Table (if available)
    if (frm.doc.taxes) {
        frm.doc.taxes.forEach(row => {
            if (default_cost_center) {
                frappe.model.set_value(row.doctype, row.name, 'cost_center', default_cost_center);
            }
        });
    }

    frm.refresh_fields();
}


function extract_branch_code(naming_series) {
    // Convert naming series to uppercase for case-insensitive comparison
    let series_upper = naming_series.toUpperCase();

    // Check for the presence of AUH, AIN, or FUJ
    if (series_upper.includes("AUH")) {
        return "AUH";
    } else if (series_upper.includes("AIN")) {
        return "AIN";
    } else if (series_upper.includes("FUJ")) {
        return "FUJ";
    }

    // Return null if no valid branch code is found
    return null;
}
