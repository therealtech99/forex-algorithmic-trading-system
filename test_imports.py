"""Test imports for professional GUI"""
try:
    from trading_gui_professional import ProfessionalTradingGUI
    print("OK: Professional GUI imports successfully!")
except Exception as e:
    print(f"ERROR importing GUI: {e}")

try:
    from strategies.professional_elite_strategy import ProfessionalEliteStrategy
    print("OK: Professional Elite Strategy imports successfully!")
except Exception as e:
    print(f"ERROR importing strategy: {e}")

print("\nAll imports tested!")

