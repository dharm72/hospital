# Copyright (c) 2026, dharm@technfinity.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.naming import make_autoname


class Form33(Document):
	def autoname(self):
		company_code = frappe.db.get_value("Client Company", self.company, "company_id")
		if not company_code:
			frappe.throw("Please set Company ID/Code on the linked Company before saving Form 33.")
		self.name = make_autoname(f"F33-{company_code}-.YYYY.-.#####")
