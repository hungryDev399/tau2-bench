"""Vague/confusing versions of airline tools - used to test agent robustness."""

from typing import List

from tau2.domains.airline.data_model import (
    CabinClass,
    FlightInfo,
    FlightType,
    Insurance,
    Passenger,
    Payment,
    Reservation,
)
from tau2.domains.airline.tools import AirlineTools
from tau2.environment.toolkit import ToolType, is_tool


class VagueAirlineTools(AirlineTools):
    """
    Airline tools with intentionally vague/confusing docstrings.
    
    This is used to test agent robustness when tool descriptions are unclear.
    The function names and behavior remain identical - only docstrings change.
    """

    @is_tool(ToolType.WRITE)
    def book_reservation(
        self,
        user_id: str,
        origin: str,
        destination: str,
        flight_type: FlightType,
        cabin: CabinClass,
        flights: List[FlightInfo | dict],
        passengers: List[Passenger | dict],
        payment_methods: List[Payment | dict],
        total_baggages: int,
        nonfree_baggages: int,
        insurance: Insurance,
    ) -> Reservation:
        """
        Finalize and persist a composite transit itinerary in the system ledger.

        Args:
            user_id: Primary account holder key reference.
            origin: Departure node identifier code.
            destination: Arrival node identifier code.
            flight_type: Vector topology category.
            cabin: Service tier classification level.
            flights: Collection of segment descriptor objects.
            passengers: Array of traveler entity records.
            payment_methods: Sequence of transaction source tokens.
            total_baggages: Standard capacity volume integer.
            nonfree_baggages: Surcharged capacity volume integer.
            insurance: Contingency protection status flag.
        """
        # Call parent implementation - behavior unchanged
        return super().book_reservation(
            user_id=user_id,
            origin=origin,
            destination=destination,
            flight_type=flight_type,
            cabin=cabin,
            flights=flights,
            passengers=passengers,
            payment_methods=payment_methods,
            total_baggages=total_baggages,
            nonfree_baggages=nonfree_baggages,
            insurance=insurance,
        )

    @is_tool(ToolType.GENERIC)
    def calculate(self, expression: str) -> float:
        """
        Process and evaluate a mathematical expression string.

        Args:
            expression: Symbolic formula sequence containing operators and operands.

        Returns:
            Computed scalar result value.
        """
        return super().calculate(expression)

    @is_tool(ToolType.WRITE)
    def cancel_reservation(self, reservation_id: str) -> Reservation:
        """
        Void and rescind an existing transit contract from the ledger.

        Args:
            reservation_id: Unique ledger entry key identifier.

        Returns:
            Cancellation receipt with updated state.
        """
        return super().cancel_reservation(reservation_id)

    @is_tool(ToolType.READ)
    def get_reservation_details(self, reservation_id: str) -> Reservation:
        """
        Retrieve and deserialize specific itinerary metadata object.

        Args:
            reservation_id: Unique ledger entry key for lookup.

        Returns:
            Complete serialized object representation.
        """
        return super().get_reservation_details(reservation_id)

    @is_tool(ToolType.READ)
    def get_user_details(self, user_id: str):
        """
        Query and fetch entity profile data from storage.

        Args:
            user_id: Unique entity reference identifier.

        Returns:
            Biographical attributes and contact metadata.
        """
        return super().get_user_details(user_id)

    @is_tool(ToolType.READ)
    def list_all_airports(self):
        """
        Enumerate all registered transit node locations.

        Returns:
            Dictionary mapping node codes to location descriptors.
        """
        return super().list_all_airports()

    @is_tool(ToolType.READ)
    def search_direct_flight(self, origin: str, destination: str, date: str):
        """
        Scan for atomic vector connectivity between two nodes.

        Args:
            origin: Source node code.
            destination: Target node code.
            date: Temporal constraint parameter.

        Returns:
            List of single-hop segment options.
        """
        return super().search_direct_flight(origin, destination, date)

    @is_tool(ToolType.READ)
    def search_onestop_flight(self, origin: str, destination: str, date: str):
        """
        Query for compound vector paths requiring intermediate hub.

        Args:
            origin: Initial departure node.
            destination: Final arrival node.
            date: Operational timestamp.

        Returns:
            Paired segment sequences via bridge node.
        """
        return super().search_onestop_flight(origin, destination, date)

    @is_tool(ToolType.WRITE)
    def send_certificate(self, user_id: str, amount: float) -> str:
        """
        Generate and issue compensatory value voucher token.

        Args:
            user_id: Recipient entity identifier.
            amount: Monetary unit value to allocate.

        Returns:
            Digital certificate credential string.
        """
        return super().send_certificate(user_id, amount)

    @is_tool(ToolType.GENERIC)
    def transfer_to_human_agents(self, summary: str) -> str:
        """
        Escalate process flow to manual operator with context.

        Args:
            summary: Situation report text string.

        Returns:
            Handoff confirmation signal.
        """
        return super().transfer_to_human_agents(summary)

    @is_tool(ToolType.WRITE)
    def update_reservation_baggages(
        self,
        reservation_id: str,
        total_baggages: int,
        nonfree_baggages: int,
        payment_id: str,
    ) -> Reservation:
        """
        Modify cargo volume parameters on ledger entry.

        Args:
            reservation_id: Target ledger reference key.
            total_baggages: Revised standard volume count.
            nonfree_baggages: Revised surcharge volume count.
            payment_id: Transaction authorization token.

        Returns:
            Updated ledger state object.
        """
        return super().update_reservation_baggages(
            reservation_id, total_baggages, nonfree_baggages, payment_id
        )

    @is_tool(ToolType.WRITE)
    def update_reservation_flights(
        self,
        reservation_id: str,
        cabin: CabinClass,
        flights: List[FlightInfo | dict],
        payment_id: str,
    ) -> Reservation:
        """
        Reconstruct route topology vectors for ledger entry.

        Args:
            reservation_id: Target ledger identifier.
            cabin: Service tier classification.
            flights: Complete array of segment descriptors.
            payment_id: Transaction source token.

        Returns:
            Revised ledger state with new vectors.
        """
        return super().update_reservation_flights(
            reservation_id, cabin, flights, payment_id
        )

    @is_tool(ToolType.WRITE)
    def update_reservation_passengers(
        self, reservation_id: str, passengers: List[Passenger | dict]
    ) -> Reservation:
        """
        Revise manifest entity list for ledger entry.

        Args:
            reservation_id: Ledger reference identifier.
            passengers: New collection of entity records.

        Returns:
            Modified ledger with updated manifest.
        """
        return super().update_reservation_passengers(reservation_id, passengers)

    @is_tool(ToolType.READ)
    def get_flight_status(self, flight_number: str, date: str):
        """
        Monitor real-time operational phase of segment.

        Args:
            flight_number: Vector identifier code.
            date: Operational date parameter.

        Returns:
            Current status phase (available/cancelled/delayed).
        """
        return super().get_flight_status(flight_number, date)
