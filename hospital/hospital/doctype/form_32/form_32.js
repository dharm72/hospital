// Copyright (c) 2026, dharm@technfinity.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Form 32", {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__("Print Form 32 + 33"), () => {
				open_form_32_33_pdf([frm.doc.name]);
			});
		}
	},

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

// Opens one PDF: Form 32 (landscape) then its Form 33 (portrait), for each name.
// Uses the Default Print Format of Form 32 and Form 33 (set in Customize Form).
// In the list view the same print is the "Also print Form 33" tick in "Print Now (PDF)".
function open_form_32_33_pdf(names) {
	const url =
		"/api/method/hospital.hospital.doctype.form_32.form_32.print_form_32_and_33?names=" +
		encodeURIComponent(JSON.stringify(names));
	window.open(frappe.urllib.get_full_url(url));
}