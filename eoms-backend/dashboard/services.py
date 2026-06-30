class ProductivityCalculationService:
    @staticmethod
    def calculate_productivity(approved_tonnage, allocation_percentage=100.0):
        """
        Calculates productivity metrics for employees based on approved tonnage
        and their project allocation percentage.
        Formula: (Approved Tonnage / (Allocation Percentage / 100)) * multiplier
        """
        # If allocation percentage is 0, default to 100% to avoid division by zero
        factor = float(allocation_percentage) / 100.0 if allocation_percentage else 1.0
        if factor <= 0:
            factor = 1.0
        
        # Productive index calculation (can be customized)
        productivity_index = float(approved_tonnage) / factor
        return round(productivity_index, 2)
