# # Copyright (c) 2026, dharm@technfinity.com and contributors
# # For license information, please see license.txt

# import frappe
# from frappe.model.document import Document
# from frappe.model.naming import make_autoname


# class Form32(Document):
# 	def autoname(self):
# 		company_code = frappe.db.get_value("Client Company", self.company, "company_id")
# 		if not company_code:
# 			frappe.throw("Please set Company ID/Code on the linked Company before saving Form 32.")
# 		self.name = make_autoname(f"F32-{company_code}-.YYYY.-.#####")

# 	def after_insert(self):
# 		self.create_form_33()

# 	def on_submit(self):
# 		self.set_client_employee()

# 	def create_form_33(self):
# 		common_fields = [
# 			"unique_id",
# 			"company",
# 			"worker_name",
# 			"gender",
# 			"dob_age",
# 			"photo",
# 			"serial_number_register",
# 			"present_complain",
# 			"temperature_f",
# 			"bp_mmhg",
# 			"height_cm",
# 			"weight_kg",
# 			"chest_before_cm",
# 			"chest_after_cm",
# 			"pulse_per_min",
# 			"near_with_re",
# 			"near_without_re",
# 			"distant_with_re",
# 			"distant_without_re",
# 			"near_with_le",
# 			"near_without_le",
# 			"distant_with_le",
# 			"distant_without_le",
# 			"signature_of_the_factory_medical_officer_with_date",
# 		]

# 		form_33 = frappe.new_doc("Form 33")
# 		for fieldname in common_fields:
# 			form_33.set(fieldname, self.get(fieldname))
# 		form_33.form_32 = self.name
# 		form_33.insert(ignore_permissions=True)

# 	def set_client_employee(self):
# 		if not self.unique_id:
# 			return

# 		if frappe.db.exists("Client Employee", self.unique_id):
# 			self.client_employee = self.unique_id
# 			return

# 		employee = frappe.get_doc({
# 			"doctype": "Client Employee",
# 			"unique_id": self.unique_id,
# 			"company": self.company,
# 			"employee_name": self.worker_name,
# 			"gender": self.gender,
# 			"dob_age": self.dob_age,
# 			"photo": self.photo,
# 			"serial_number_register": self.serial_number_register,
# 		})
# 		employee.insert(ignore_permissions=True)
# 		self.client_employee = employee.name


# @frappe.whitelist()
# def get_client_employee(unique_id):
# 	if not unique_id or not frappe.db.exists("Client Employee", unique_id):
# 		return {}
# 	return frappe.db.get_value(
# 		"Client Employee",
# 		unique_id,
# 		["company", "employee_name", "gender", "dob_age", "photo", "serial_number_register"],
# 		as_dict=True,
# 	)


# Copyright (c) 2026, dharm@technfinity.com and contributors
# For license information, please see license.txt

# import frappe
# from frappe.model import no_value_fields
# from frappe.model.document import Document
# from frappe.model.naming import make_autoname

# # Forms that are auto-created from every Form 32 (manual entry or Excel import).
# LINKED_FORMS = ("Form 33", "Form 5")

# # Every Form 32 field whose fieldname also exists on the target form is copied
# # automatically. List here only the fields that are named differently.
# # {target doctype: {Form 32 fieldname: target fieldname}}
# FIELD_MAP = {
# 	"Form 33": {
# 		"exam_date": "date_of_examination",
# 	},
# 	"Form 5": {
# 		"exam_date": "date_of_examination",
# 		"residence": "permanent_address",
# 	},
# }

# # Form 32 fields that must never be copied to the linked forms.
# SKIP_FIELDS = ("client_employee", "form_32", "amended_from", "naming_series")


# class Form32(Document):
# 	def autoname(self):
# 		company_code = frappe.db.get_value("Client Company", self.company, "company_id")
# 		if not company_code:
# 			frappe.throw("Please set Company ID/Code on the linked Company before saving Form 32.")
# 		self.name = make_autoname(f"F32-{company_code}-.YYYY.-.#####")

# 	def before_insert(self):
# 		self.set_client_employee()

# 	def after_insert(self):
# 		for doctype in LINKED_FORMS:
# 			self.create_linked_form(doctype)

# 	def create_linked_form(self, doctype):
# 		if frappe.db.exists(doctype, {"form_32": self.name}):
# 			return

# 		doc = frappe.new_doc(doctype)
# 		copy_common_fields(self, doc)
# 		doc.form_32 = self.name
# 		# The linked form is a draft that the doctor completes later, so its own
# 		# mandatory fields must not block the Form 32 import.
# 		doc.flags.ignore_mandatory = True
# 		doc.insert(ignore_permissions=True)

# 	def set_client_employee(self):
# 		if not self.unique_id:
# 			return

# 		if frappe.db.exists("Client Employee", self.unique_id):
# 			self.client_employee = self.unique_id
# 			return

# 		employee = frappe.get_doc(
# 			{
# 				"doctype": "Client Employee",
# 				"unique_id": self.unique_id,
# 				"company": self.company,
# 				"employee_name": self.worker_name,
# 				"fathers_name": self.father_name,
# 				"gender": self.gender,
# 				"dob_age": self.dob_age,
# 				"residence": self.residence,
# 				"photo": self.photo,
# 				"serial_number_register": self.serial_number_register,
# 			}
# 		)
# 		employee.insert(ignore_permissions=True)
# 		self.client_employee = employee.name


# def copy_common_fields(source, target):
# 	"""Copy every value field of `source` that also exists on `target`."""
# 	target_meta = frappe.get_meta(target.doctype)
# 	field_map = FIELD_MAP.get(target.doctype, {})

# 	for df in source.meta.fields:
# 		if df.fieldtype in no_value_fields or df.fieldname in SKIP_FIELDS:
# 			continue
# 		target_fieldname = field_map.get(df.fieldname, df.fieldname)
# 		if target_meta.has_field(target_fieldname):
# 			target.set(target_fieldname, source.get(df.fieldname))


# @frappe.whitelist()
# def get_client_employee(unique_id):
# 	if not unique_id or not frappe.db.exists("Client Employee", unique_id):
# 		return {}
# 	return frappe.db.get_value(
# 		"Client Employee",
# 		unique_id,
# 		["company", "employee_name", "gender", "dob_age", "photo", "serial_number_register"],
# 		as_dict=True,
# 	)

# 11-10-2026 10:19:18
# Copyright (c) 2026, dharm@technfinity.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model import no_value_fields
from frappe.model.document import Document
from frappe.model.naming import getseries, make_autoname

# Forms that are auto-created from every Form 32 (manual entry or Excel import).
LINKED_FORMS = ("Form 33", "Form 5")

# Every Form 32 field whose fieldname also exists on the target form is copied
# automatically. List here only the fields that are named differently.
# {target doctype: {Form 32 fieldname: target fieldname}}
FIELD_MAP = {
	"Form 33": {
		"exam_date": "date_of_examination",
		"fit_unfit_result": "worker_status",
		# Enable if "Reasons for Such Withdrawal" is the same as the unfit reason:
		# "reason_for_withdrawal": "reason",
	},
	"Form 5": {
		"exam_date": "date_of_examination",
		"residence": "permanent_address",
		# Enable if "Nature of Job or Occupation" is the same as the work profile:
		# "nature_of_job": "work_profile",
	},
}

# Form 32 fields that must never be copied to the linked forms.
SKIP_FIELDS = ("client_employee", "form_32", "amended_from", "naming_series")

# Placeholder values that mean "no Unique ID was entered".
EMPTY_VALUES = ("", "n/a", "na")


class Form32(Document):
	def autoname(self):
		company_code = frappe.db.get_value("Client Company", self.company, "company_id")
		if not company_code:
			frappe.throw("Please set Company ID/Code on the linked Company before saving Form 32.")
		self.name = make_autoname(f"F32-{company_code}-.YYYY.-.#####")

	def before_insert(self):
		self.set_unique_id()
		self.set_serial_number_register()
		self.set_client_employee()

	def after_insert(self):
		for doctype in LINKED_FORMS:
			self.create_linked_form(doctype)

	def create_linked_form(self, doctype):
		if frappe.db.exists(doctype, {"form_32": self.name}):
			return

		doc = frappe.new_doc(doctype)
		copy_common_fields(self, doc)
		doc.form_32 = self.name
		# The linked form is a draft that the doctor completes later, so its own
		# mandatory fields must not block the Form 32 import.
		doc.flags.ignore_mandatory = True
		doc.insert(ignore_permissions=True)

	def set_unique_id(self):
		"""Give new workers an ID like TNR-0001: company_id + running number per company.

		If a real Unique ID is already entered (existing worker coming for re-examination),
		it is kept as it is. Blank or "N/A" means a new worker, so a new ID is generated.
		"""
		unique_id = (self.unique_id or "").strip()
		if unique_id.lower() not in EMPTY_VALUES:
			self.unique_id = unique_id
			return

		company_code = (frappe.db.get_value("Client Company", self.company, "company_id") or "").strip()
		if not company_code:
			frappe.throw("Please set Company ID/Code on the linked Company before saving Form 32.")

		# Separate counter per company. Skip any number already used, e.g. IDs typed by hand earlier.
		while True:
			unique_id = f"{company_code}-{getseries(f'UID-{company_code}-', 4)}"
			if not frappe.db.exists("Client Employee", unique_id) and not frappe.db.exists(
				"Form 32", {"unique_id": unique_id}
			):
				break

		self.unique_id = unique_id

	def set_serial_number_register(self):
		"""Serial number = number part of the Unique ID (TNR-0001 -> 1).

		A serial number that is already entered is kept as it is.
		"""
		serial = str(self.serial_number_register or "").strip()
		if serial.lower() not in EMPTY_VALUES:
			self.serial_number_register = serial
			return

		number = (self.unique_id or "").strip().rsplit("-", 1)[-1]
		if number.isdigit():
			self.serial_number_register = str(int(number))

	def set_client_employee(self):
		unique_id = (self.unique_id or "").strip()
		# "N/A" is the field default, not a real ID: do not create or link an employee for it.
		if unique_id.lower() in EMPTY_VALUES:
			return

		if frappe.db.exists("Client Employee", unique_id):
			self.client_employee = unique_id
			return

		employee = frappe.get_doc(
			{
				"doctype": "Client Employee",
				"unique_id": unique_id,
				"company": self.company,
				"employee_name": self.worker_name,
				"fathers_name": self.father_name,
				"gender": self.gender,
				"dob_age": self.dob_age,
				"residence": self.residence,
				"photo": self.photo,
				"serial_number_register": self.serial_number_register,
			}
		)
		employee.insert(ignore_permissions=True)
		self.client_employee = employee.name


def copy_common_fields(source, target):
	"""Copy every value field of `source` that also exists on `target`."""
	target_meta = frappe.get_meta(target.doctype)
	field_map = FIELD_MAP.get(target.doctype, {})

	for df in source.meta.fields:
		if df.fieldtype in no_value_fields or df.fieldname in SKIP_FIELDS:
			continue
		target_fieldname = field_map.get(df.fieldname, df.fieldname)
		if target_meta.has_field(target_fieldname):
			target.set(target_fieldname, source.get(df.fieldname))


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

# ---------------------------------------------------------------------------
# Combined print: Form 32 (landscape) + its Form 33 (portrait) in one PDF
# ---------------------------------------------------------------------------
@frappe.whitelist()
def print_form_32_and_33(names, format_32=None, format_33=None, letterhead=None):
	"""One PDF: for each selected Form 32 -> its Form 32 page(s), then its Form 33 page(s).

	Each form is rendered with its own print format, so Form 32 stays landscape and
	Form 33 stays portrait. If a format is not passed, the DocType's Default Print
	Format is used (set it in Customize Form).
	"""
	import json

	from frappe.utils.pdf import get_file_data_from_writer
	from pypdf import PdfWriter

	try:
		names = json.loads(names) if isinstance(names, str) else names
	except ValueError:
		names = [names]  # a single plain name
	if isinstance(names, str):
		names = [names]
	if not names:
		frappe.throw("Please select at least one Form 32.")

	format_32 = get_print_format_for("Form 32", format_32)
	format_33 = get_print_format_for("Form 33", format_33)
	no_letterhead = 0 if letterhead else 1

	writer = PdfWriter()
	for name in names:
		form_32 = frappe.get_doc("Form 32", name)
		form_32.check_permission("print")
		frappe.get_print(
			"Form 32", name, format_32, doc=form_32, as_pdf=True, output=writer,
			letterhead=letterhead, no_letterhead=no_letterhead,
		)

		form_33_name = frappe.db.get_value("Form 33", {"form_32": name}, "name", order_by="creation desc")
		if form_33_name:
			form_33 = frappe.get_doc("Form 33", form_33_name)
			form_33.check_permission("print")
			frappe.get_print(
				"Form 33", form_33_name, format_33, doc=form_33, as_pdf=True, output=writer,
				letterhead=letterhead, no_letterhead=no_letterhead,
			)

	filename = f"{names[0]}-Form-32-33" if len(names) == 1 else "Form-32-33"
	frappe.local.response.filename = filename.replace(" ", "-").replace("/", "-") + ".pdf"
	frappe.local.response.filecontent = get_file_data_from_writer(writer)
	frappe.local.response.type = "pdf"


def get_print_format_for(doctype, print_format=None):
	"""Use the chosen format if it belongs to this DocType, else the DocType's default."""
	if print_format:
		if frappe.db.get_value("Print Format", print_format, "doc_type") != doctype:
			frappe.throw(f"Print Format {print_format} is not a {doctype} print format.")
		return print_format
	return frappe.get_meta(doctype).default_print_format or "Standard"