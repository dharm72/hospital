# Copyright (c) 2026, dharm@technfinity.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.naming import make_autoname


class Form32(Document):
	def autoname(self):
		company_code = frappe.db.get_value("Client Company", self.company, "company_id")
		if not company_code:
			frappe.throw("Please set Company ID/Code on the linked Company before saving Form 32.")
		self.name = make_autoname(f"F32-{company_code}-.YYYY.-.#####")

	def after_insert(self):
		self.create_form_33()

	def on_submit(self):
		self.set_client_employee()

	def create_form_33(self):
		common_fields = [
			"unique_id",
			"company",
			"worker_name",
			"gender",
			"dob_age",
			"photo",
			"serial_number_register",
			"present_complain",
			"temperature_f",
			"bp_mmhg",
			"height_cm",
			"weight_kg",
			"chest_before_cm",
			"chest_after_cm",
			"pulse_per_min",
			"near_with_re",
			"near_without_re",
			"distant_with_re",
			"distant_without_re",
			"near_with_le",
			"near_without_le",
			"distant_with_le",
			"distant_without_le",
		]

		form_33 = frappe.new_doc("Form 33")
		for fieldname in common_fields:
			form_33.set(fieldname, self.get(fieldname))
		form_33.form_32 = self.name
		form_33.insert(ignore_permissions=True)

	def set_client_employee(self):
		if not self.unique_id:
			return

		if frappe.db.exists("Client Employee", self.unique_id):
			self.client_employee = self.unique_id
			return

		employee = frappe.get_doc({
			"doctype": "Client Employee",
			"unique_id": self.unique_id,
			"company": self.company,
			"employee_name": self.worker_name,
			"gender": self.gender,
			"dob_age": self.dob_age,
			"photo": self.photo,
			"serial_number_register": self.serial_number_register,
		})
		employee.insert(ignore_permissions=True)
		self.client_employee = employee.name


@frappe.whitelist()
def get_client_employee(unique_id):
	if not unique_id or not frappe.db.exists("Client Employee", unique_id):
		return {}
	return frappe.db.get_value(
		"Client Employee",
		unique_id,
		["company", "employee_name", "gender", "dob_age", "photo", "serial_number_register"],
		as_dict=True,
	)
