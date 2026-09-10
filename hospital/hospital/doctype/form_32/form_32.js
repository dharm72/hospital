// Copyright (c) 2026, dharm@technfinity.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Form 32", {
	unique_id(frm) {
		if (!frm.doc.unique_id) {
			return;
		}
		frappe.call({
			method: "hospital.hospital.doctype.form_32.form_32.get_client_employee",
			args: { unique_id: frm.doc.unique_id },
			callback(r) {
				if (r.message && r.message.employee_name) {
					frm.set_value("company", r.message.company);
					frm.set_value("worker_name", r.message.employee_name);
					frm.set_value("gender", r.message.gender);
					frm.set_value("dob_age", r.message.dob_age);
					frm.set_value("serial_number_register", r.message.serial_number_register);
					if (r.message.photo) {
						frm.set_value("photo", r.message.photo);
					}
					frappe.show_alert({ message: __("Existing worker found and details loaded"), indicator: "green" });
				}
			},
		});
	},
});
