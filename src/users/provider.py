"""
Provider User Class

This module defines the `Provider` user class, which represents a healthcare
provider in the DrChrono EHR system. It specifies the tasks that a provider
user will perform during the performance tests.
"""

from src.tasks.clinical_and_regulatory.appointments import AppointmentTasks
from src.users.drc_user import DRCUsers


class Provider(DRCUsers):
    """
    This class represents a provider user in the DrChrono EHR system.
    It inherits from DRCUsers and defines the tasks that the provider can perform.
    """

    tasks = (AppointmentTasks,)
