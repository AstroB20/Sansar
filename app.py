import streamlit as st
import json
import os
from datetime import datetime

# Page configuration - Simple and clean
st.set_page_config(
    page_title="Simple Family Tree",
    page_icon="👨‍👩‍👧‍👦",
    layout="wide"
)

# Simple custom styling
st.markdown("""
<style>
    .member-card {
        padding: 15px;
        border-radius: 10px;
        background: #f0f2f6;
        margin: 10px 0;
        border-left: 4px solid #4CAF50;
    }
</style>
""", unsafe_allow_html=True)

# File paths
DATA_FILE = "family_data.json"

def load_data():
    """Load family data"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {"people": [], "relationships": []}

def save_data(data):
    """Save family data"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def add_person(name, relation_to_you="", notes=""):
    """Add a person"""
    data = load_data()
    person_id = len(data["people"]) + 1
    
    person = {
        "id": person_id,
        "name": name,
        "relation_to_you": relation_to_you,
        "notes": notes,
        "added_date": datetime.now().strftime("%Y-%m-%d")
    }
    
    data["people"].append(person)
    save_data(data)
    return person_id

def add_relationship(person1_name, relationship, person2_name):
    """Add relationship between two people"""
    data = load_data()
    
    relationship_entry = {
        "person1": person1_name,
        "relationship": relationship,
        "person2": person2_name,
        "date_added": datetime.now().strftime("%Y-%m-%d")
    }
    
    data["relationships"].append(relationship_entry)
    save_data(data)

def main():
    """Main app"""
    
    # Title
    st.title("👨‍👩‍👧‍👦 Simple Family Tree")
    st.markdown("**A simple way to remember your relatives and how you're related**")
    
    # Initialize data
    if 'data' not in st.session_state:
        st.session_state.data = load_data()
    
    # Sidebar menu
    st.sidebar.title("Menu")
    option = st.sidebar.radio(
        "What would you like to do?",
        ["📋 View Family", "➕ Add Person", "🔗 Add Relationship", "🌳 View Tree"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info("**Tip:** Start by adding yourself, then add family members.")
    
    # Option 1: View Family
    if option == "📋 View Family":
        st.header("Your Family Members")
        
        if not st.session_state.data["people"]:
            st.info("No family members yet. Add your first one!")
        else:
            for person in st.session_state.data["people"]:
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 1])
                    with col1:
                        st.markdown(f"### {person['name']}")
                        if person['relation_to_you']:
                            st.write(f"**Relation:** {person['relation_to_you']}")
                        if person['notes']:
                            st.write(f"*{person['notes']}*")
                    with col2:
                        st.write(f"ID: {person['id']}")
                        st.write(f"Added: {person['added_date']}")
                    with col3:
                        if st.button("Edit", key=f"edit_{person['id']}"):
                            st.session_state.edit_person = person
                    
                    st.divider()
        
        # Show relationships
        if st.session_state.data["relationships"]:
            st.header("Family Relationships")
            for rel in st.session_state.data["relationships"]:
                st.write(f"**{rel['person1']}** → *{rel['relationship']}* → **{rel['person2']}**")
                st.divider()
    
    # Option 2: Add Person
    elif option == "➕ Add Person":
        st.header("Add a Family Member")
        
        with st.form("add_person_form"):
            name = st.text_input("Full Name *", placeholder="Enter full name")
            
            # Simple relationship suggestions
            common_relations = [
                "Select relation...",
                "Myself",
                "Father", "Mother",
                "Husband", "Wife",
                "Son", "Daughter",
                "Brother", "Sister",
                "Grandfather", "Grandmother",
                "Uncle", "Aunt",
                "Cousin",
                "Father-in-law", "Mother-in-law",
                "Friend"
            ]
            
            relation = st.selectbox("How are you related?", common_relations)
            
            notes = st.text_area("Notes (Optional)", 
                               placeholder="Anything to remember? E.g., 'Lives in Mumbai', 'Doctor', 'Favorite food is...'",
                               height=100)
            
            submitted = st.form_submit_button("Add to Family")
            
            if submitted:
                if not name:
                    st.error("Please enter a name!")
                else:
                    add_person(name, relation if relation != "Select relation..." else "", notes)
                    st.success(f"✅ {name} added to your family!")
                    st.balloons()
                    st.session_state.data = load_data()
    
    # Option 3: Add Relationship
    elif option == "🔗 Add Relationship":
        st.header("Connect Family Members")
        
        data = st.session_state.data
        
        if len(data["people"]) < 2:
            st.warning("You need at least 2 people to create relationships!")
            return
        
        with st.form("add_relationship_form"):
            # Get all people names
            people_names = [p["name"] for p in data["people"]]
            
            col1, col2 = st.columns(2)
            with col1:
                person1 = st.selectbox("First Person", people_names)
            with col2:
                # Don't show person1 in second list
                other_people = [p for p in people_names if p != person1]
                person2 = st.selectbox("Second Person", other_people)
            
            # Simple relationship types
            relationship_types = [
                "is married to",
                "is father of",
                "is mother of",
                "is son of",
                "is daughter of",
                "is brother of",
                "is sister of",
                "is uncle of",
                "is aunt of",
                "is grandfather of",
                "is grandmother of",
                "is cousin of",
                "is friend of",
                "works with",
                "lives with"
            ]
            
            relationship = st.selectbox("Relationship", relationship_types)
            
            submitted = st.form_submit_button("Add Relationship")
            
            if submitted:
                if person1 == person2:
                    st.error("Please select two different people!")
                else:
                    add_relationship(person1, relationship, person2)
                    st.success(f"✅ Added: {person1} {relationship} {person2}")
                    st.session_state.data = load_data()
    
    # Option 4: View Tree (Simple version)
    elif option == "🌳 View Tree":
        st.header("Your Family Tree")
        
        data = st.session_state.data
        
        if not data["people"]:
            st.info("Add some family members first!")
        else:
            # Simple hierarchical view
            st.subheader("Family Members:")
            
            # Group by relation to you
            relations = {}
            for person in data["people"]:
                relation = person.get('relation_to_you', 'Other')
                if relation not in relations:
                    relations[relation] = []
                relations[relation].append(person)
            
            # Display by relation groups
            for relation, people in relations.items():
                if relation:  # Skip empty relation
                    with st.expander(f"📁 {relation} ({len(people)})"):
                        for person in people:
                            st.write(f"• **{person['name']}**")
                            if person.get('notes'):
                                st.caption(f"  {person['notes']}")
            
            # Simple relationship diagram
            st.subheader("Connections:")
            if data["relationships"]:
                for rel in data["relationships"]:
                    st.write(f"🔗 **{rel['person1']}** → *{rel['relationship']}* → **{rel['person2']}**")
            else:
                st.info("No relationships defined yet. Add some connections!")
    
    # Footer
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.caption(f"Total Family Members: {len(st.session_state.data['people'])}")
    with col2:
        st.caption(f"Total Relationships: {len(st.session_state.data['relationships'])}")

if __name__ == "__main__":
    main()