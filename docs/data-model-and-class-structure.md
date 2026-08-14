# Example Data Model and Class Structures

This appendix provides an example detailed technical overview of the Meta-Framework's traceability record data model. It describes a class structure that underpins traceability records, ensuring interoperability and structured data capture across supply chain ecosystems. The information in this appendix is intended for developers, system architects, and ecosystem implementers responsible for integrating traceability mechanisms into their platforms.

The Meta-Framework defines a hierarchical class structure in which all traceability records could inherit from a common Traceability_Record superclass. Such a design helps ensure that shared attributes, such as timestamps and organization identifiers, are consistently maintained across all event types while still allowing for event-specific extensions in subclasses.

## UML Class Structure of Traceability Records

The following UML diagram (Figure 1) illustrates the class hierarchy of traceability records, demonstrating how event-specific records (e.g., make, assemble, ship, receive, and employ) inherit from a common base class, the Traceability_Record.

<div style="text-align: center;">

![A unified modeling language (UML) class diagram depicting class inheritance of attributes by Make, Assemble, Ship, Receive, and Employ subclasses.  The subclasses inherit from a Traceability Record.][figure01]

</div>

## Traceability_Record Superclass

The `Traceability_Record` superclass defines the core attributes shared by all traceability records. The table below provides definitions and example data, including proxy fields to accommodate scenarios in which records are generated on behalf of another entity (e.g., a rancher using an external management system).

<div style="text-align: center;">

![A diagram of the Traceability_Record class and attributes.][figure02a]

![A diagram of the Traceability_Record_Type_Enum enumeration and literals.][figure02b]

</div>

| Data Attribute | Description | Example Type / Values |
| -- | -- | -- |
| Record_ID | Globally unique identifier for each Traceability Record. | UUID: 550e8400-e29b-4... |
| Event_Occurrence_Timestamp | Timestamp indicating the date and time of the traceability event occurrence. | ISO 8601: 2025-03-15T14:30:00Z |
| Event_Recorded_Timestamp | Timestamp indicating the date and time of the recording of the traceability event within the ecosystem. | ISO 8601: 2025-03-15T14:35:45Z |
| Organization_ID | Identifier for the organization responsible for the traceability event (e.g., Company or Business Unit). | String, UUID: ORG-123456 |
| Subunit_ID | Identifier for the sub-unit of the organization where the event occurred (e.g., Factory). | String, UUID: FAB-01 DEPT-004 |
| Record_Type_ID | Code indicating the subclass of traceability event. | Enum: MAKE, ASSEMBLE, SHIP, RECEIVE, EMPLOY |
| Is_Proxy | Boolean indicating if this record is submitted on behalf of another entity. | Boolean: true / false |
| On_Behalf_Of_Org_ID | If a proxy, the identifier for the organization the record is created on behalf of (can account for a wide variety of org names). | String, UUID |

>**Note on Timestamps:** The recording of an event in the ecosystem may occur later than the event itself. Capturing the correct time for an event occurrence can be critical to root cause analysis or identifying at-risk products. To avoid ambiguity, the event occurrence time is explicitly separated from the time of recording.

>**Note on Identifiers:** `Organization_ID` and `Subunit_ID` Identifiers are intended to represent publicly recognized business entities or functional units. They are not expected to include personal or private information.

>**Note on `Record_Type_ID`:** The list of record types would likely expand in the future as new traceability use cases require tracking of additional phases of a product life cycle beyond those considered in this paper.

## Traceability Record Supporting Data Objects

In addition to the core attributes defined in the Traceability_Record superclass, the Meta-Framework defines several supporting data objects that enable structured and flexible traceability record construction. These supporting objects provide the mechanisms for capturing event-specific metadata, linking records across ecosystems, and referencing external resources that enhance traceability, compliance, and validation efforts. These supporting objects include:

* Key-Value Pair objects for representing structured metadata within event-specific data blocks.
* Traceability Link objects for securely linking a traceability record to its precursors and enabling hash-based verification of record integrity.
* Supplemental Link objects for referencing auxiliary data sources, such as compliance reports or external documentation that may be required to fulfill stakeholder requirements.

Each supporting object has a defined attribute structure that contributes to the traceability chain's interoperability, security, and scalability. The following subsections describe each supporting data object and its role within the broader Meta-Framework data model.

### Key-Value Pair Data Objects

To represent structured metadata within an event data block.

<div style="text-align: center;">

![A diagram of the Key_Value_Pair class and attributes.][figure03]

</div>

| Data Attribute | Description | Example Types / Values |
| -- | -- | -- |
| Variable_Name | A label or identifier that describes the type of information being recorded. | String: "BatchID", "Serial Number" |
| Variable_Value | The actual data or information being captured. | String: "MX100-BATCH-001"<br>Number: 7.5<br>Boolean: {true/false}<br>Array/Object: {"componentID": "A12345", "status": "verified"} |

### Traceability Link Data Object

To securely link a traceability record to its precursors and enable hash-based verification of record integrity. The Meta-Framework utilizes an "Access Hash" mechanism to facilitate controlled, credential-free access to records.

<div style="text-align: center;">

![A diagram of the Traceability_Link class and attributes.][figure04]

</div>

| Data Attribute | Description | Example Types / Values |
| -- | -- | -- |
| Resource_Link | A reference to direct the requestor to access an ecosystem service to retrieve the data. | URI/URL: https://example.com/apiQuery/... |
| Parameter_Block | Parameters used to query and retrieve the record. May include a UUID + secure access hash to allow verification of authority to access. | Key: RecordID, accessHash<br>Value: b81f4e92..., 256:45ac... |
| Resource_Hash | A cryptographic hash of the full record to verify the data integrity of the returned data. | String: SHA3-256:abcd1234... |

>**Note:** The `accessHash` in the query parameters is suggested for supporting authorization to retrieve the requested record, whereas the `Resource_Hash` is used to validate that the returned information has not been altered.

### Supplemental Link Data Objects

Supplemental Link Data Objects are optional links that may include other data sources relevant to the Traceability Record, such as test data, documentation, or third-party attestations that may be too large to include within the traceability record itself. While supplemental links can provide valuable context for supply chain risk management, assurance, and compliance-related evaluations, the Meta-Framework acknowledges that this information may reside outside of the trusted data repository and may not be immediately accessible to all stakeholders without additional coordination. As such, traceability records should include all essential data needed to support pedigree and provenance validation independently of any supplemental links. This ensures that core traceability objectives can still be met, even when supplemental data is unavailable or restricted. To capture the information for supporting links to information, the following structure is defined:

<div style="text-align: center;">

![A diagram of the Supplemental_Link class and attributes.][figure05]

</div>

| Data Attribute | Description | Example Type / Value |
| -- | -- | -- |
| Data_Type_ID | A code indicating the type of data linked. | Enum: Compliance Report, TestData, Certifications |
| Resource_Link | A reference to direct the requestor to access a service to retrieve the data. | URI/URL |
| Parameter_Block | Parameters used to query and retrieve the requested data. | Key: RecordID, accessHash<br>Value: b81f4e92..., 256:45ac... |
| Resource_Hash | A hash of the full record to verify the data integrity of the returned data. | String: SHA3-256:abcd... |

## Event-Specific Subclasses

As shown in the first Figure, each supply chain event type is implemented as a subclass of `Traceability_Record`, inheriting the common attributes while defining additional event-specific attributes. These subclasses and their roles are:

- **Make_Record:** Captures the creation of new components or products, linking to raw materials (i.e., materials that did not yet have associated Traceability_Records).
- **Assemble_Record:** Represents the combination of multiple previously tracked components into a final product. Unlike a make event, which may originate a new component from untracked or raw materials, an assemble event references input materials that have already been recorded using Meta-Framework Traceability_Records. This distinction ensures that the resulting assembly maintains continuity within the traceability chain.
- **Ship_Record:** Documents the transfer of products between entities, linking to preceding events.
- **Receive_Record:** Captures the receipt of products, linking to the corresponding ship event.
- **Employ_Record:** Represents the deployment or activation of products in operational environments.

Each subclass maps a unique Tracked Entity Identifier (e.g., Product_ID, Assembly_ID, ShipmentID) to maintain the cyber-physical link between records.  Additionally, the subclasses incorporate additional traceability record data fields, including:

- **Traceability Links (List):** References to preceding records in the traceability chain.
- **Data Type Identifier (String):** Defines the schema for event-specific data.
- **Data Block (List<Key, Value>):** Captures event-specific metadata.
- **Supplemental Links (List):** External references to supplemental, non-mandatory data.

Within each subclass described in the following sections, these fields have been given subclass-specific names. 

### Make Record Subclass

A make event record includes the attributes of a traceability record and extends them with attributes peculiar to the creation of a product where no previously tracked items are used as components. 

<div style="text-align: center;">

![A diagram of the Make_Record subclass and attributes.][figure06]

</div>

| Data Attribute | Example Types / Values |
| -- | -- |
| Product_ID | String: SN-123456789, UID-987654321, Digital Twin-UUID-001 |
| Make_Type_ID | String: CHIP-TYPE-A, FDA-BATCH-PROCESS-TYPE-B, UL-508-A |
| Make_Data_Block | Material Lot: LOT-2024-001<br>Machine ID: CNC-45-AX<br>Operational Data:<br>{Temp_Value: 48.9, Temp_Unit: C,<br>  Pressure_Value: 5, Pressur_Unit: bar,<br>  Power_Value: 50, Power_Unit: W} |
| Make_Supplemental_Links | See [Supplemental Links](#supplemental-link-data-objects) [Supplemental Link 1],[Supplemental Link 2] |

>**Note:** The `Make_Suplemental_Links` field can be used to provide external/option link(s) to:
> * Manufacturing compliance reports (e.g., ISO, FDA, UL, ITAR);
> * Digital twin simulation records;
> * Inspection reports or quality control certifications; Machine log files for automation tracking.

>**Note:** The Meta-Framework operates under the assumption that a unique product identifier (`Product_ID`) is assigned to each tracked item and that a reliable method exists to immutably affix or associate this identifier with the physical or virtual product. The Meta Framework does not specify the Product ID structure, which could take various forms, including but not limited to serial number, digital twin ID, batch identifier, or industry-standard tracking number. The `Product_ID` field captures the digital representation of the ID, while the physical part of the ID can be sensed as being associated with the object. The only requirement is that the Product_ID must be unique, at least within the applicable ecosystem. The Meta-Framework enables ecosystems to define how this identifier is assigned and maintained, ensuring that traceability records remain accurate, interoperable, and securely linked to the physical or virtual product. This helps ensure that traceability records maintain a verifiable cyber-physical link, enabling stakeholders to track, authenticate, and validate product provenance with confidence.


### Assemble Record Subclass

An assemble event record includes the attributes of a traceability record and extends them with attributes peculiar to production, with which multiple previous make, assemble, or receive events are associated. This preserves the traceability of a given assembled product at the event of its fabrication or assembly tasks. Assemble events may also provide supplemental links so that traceability may be complemented by contextual or detailed information.

<div style="text-align: center;">

![A diagram of the Assemble_Record subclass and attributes.][figure07]

</div>

| Data Attribute | Example Types / Values |
| -- | -- |
| Assemble_ID | String: ASM-2024-001, UUID-987654321 |
| Assemble_Type_ID | String: IPC-7711/21, STD-883, UL-508 |
| Assemble_Component_Event_Links | See [Traceability Link](#traceability-link-data-object) [Traceability Link 1], [Traceability Link 2] |
| Assemble_Data_Block | Assembly Method: Automated SMT Placement<br>Torque_Value: 15<br>Torque_Unit: Nm |
| Assemble_Supplemental_Links | See [Supplemental Links](#supplemental-link-data-objects) [Supplemental Link 1],[Supplemental Link 2] |

>**Note:** The `Assemble_Suplemental_Links` field can be used to provide external/option link(s) to:
> * Quality inspection reports;
> * Engineering CAD files;
> * Non-destructive test (NDT) results.

>**Note:** Like the `Product_ID` in Make records, the `Assemble_ID`functions as a unique identifier for the assembled product or subassembly, allowing stakeholders to establish a verifiable cyber-physical link between the traceability record and the actual object being tracked. This identifier may take various forms, including a serial number, digital twin ID, batch identifier, or industry-standard tracking number. The `Assemble_ID` field captures the digital representation of the ID, while the physical part of the ID can be sensed as being associated with the object. The only requirement is that the `Assemble_ID` must be unique, at least within the applicable ecosystem. The Meta-Framework enables ecosystems to define how this identifier is assigned and maintained, ensuring that traceability records remain accurate, interoperable, and securely linked to the physical or virtual product.

### Ship Record Subclass

A ship event record includes the attributes of a traceability record and extends them with attributes peculiar to the transfer of an item, as depicted in Figure 8. This transfer is envisioned as the movement of products from one location and/or responsible party to another location and/or responsible party. 

<div style="text-align: center;">

![A diagram of the Ship_Record subclass and attributes.][figure08]

</div>

| Data Attribute | Example Types / Values |
| Ship_ID | String: SHIP-2024-001, LOGISTICS-45678 |
| Ship_Type_ID | String: LTL-TRUCK, AIR-FREIGHT, SEA-CONTAINER |
| Ship_Component_Event_Links | See [Traceability Link](#traceability-link-data-object) [Traceability Link 1], [Traceability Link 2] |
| Ship_Data_Block | Carrier Name: ShipIt<br>Tracking Number: 1234567890<br>Shipment Mode: Refrigerated Truck |
| Ship_Supplemental_Links | See [Supplemental Links](#supplemental-link-data-objects) [Supplemental Link 1],[Supplemental Link 2] |

>**Note:** The `Ship_Suplemental_Links` field can be used to provide external/option link(s) to:
> * Bill of Lading;
> * Customs Declarations;
> * Carrier Tracking System Links


### Receive Record Subclass

A receive event record includes the attributes of a traceability record and extends them with attributes peculiar to the receipt of items. A ship event and a receive event are expected to match up, although time will elapse between the two events. The receive event takes place at the place of consumption of the item. That is, where the item represented in the receive event will go on to become part of an extended context. This is envisioned to include target operational environments, such as critical infrastructure, as well as more complex fabrication.

<div style="text-align: center;">

![A diagram of the Receive_Record subclass and attributes.][figure09]

</div>

| Data Attribute | Example Types / Values |
| Receive_ID | String: RCV-2024-001, WAREHOUSE-45678 |
| Receive_Type_ID | String: INCOMING-INSPECTION, COLD-CHAIN-RECEIPT |
| Receive_Event_Link | See [Traceability Link](#traceability-link-data-object) [Traceability Link to corresponding Ship Event] |
| Receive_Data_Block | Receiving Location: Warehouse-3A<br>Inspection_Result: "Accepted"<br>Delivery Condition: Damaged Packaging |
| Receive_Supplemental_Links | See [Supplemental Links](#supplemental-link-data-objects) [Supplemental Link 1],[Supplemental Link 2] |

>**Note:** The `Receive_Suplemental_Links` field can be used to provide external/option link(s) to:
> * Quality inspection reports;
> * Customs clearance certificates;
> * Proof of Delivery (POD).

### Employ Record Subclass

An employ event record includes the attributes of a traceability record and extends them with attributes peculiar to the installation of an item into an operational environment. An employ event traces back to a receive event as an initial step into the overall traceability of pedigree and provenance of the operational environment’s components.

<div style="text-align: center;">

![A diagram of the Employ_Record subclass and attributes.][figure10]

</div>

| Data Attribute | Example Types / Values | 
| -- | -- |
| Employ_ID | String: EMPLOY-2024-001, DEPLOYMENT-45678 |
| Employ_Type_ID | String: LOW-IMPACT-SYSTEM, HIGH-IMPACT-SYSTEM |
| Employ_Component_Event_Links | See [Traceability Link](#traceability-link-data-object) [Traceability Link to corresponding Receive Event]
| Employ_Data_Block | Deployment_Location: Data Center 3B<br>Configuration_ID: CFG-125A<br>Security_Compliance: "Passed"<br> |
| Employ_Supplemental_Links | See [Supplemental Links](#supplemental-link-data-objects) [Supplemental Link 1],[Supplemental Link 2] |

>**Note:** The `Receive_Suplemental_Links` field can be used to provide external/option link(s) to:
> * Installation logs;
> * Configuration settings and baseline documentation;
> * Security compliance assessments.

## Example Scenarios for Data Recording and Retrieval

The following Meta-Framework use cases illustrate how the traceability goals are achievablable. The use cases are:
- **Recording Supply Chain Event Data:** This involves capturing and storing traceability records, which include supply chain event data, traceability links, and supplemental links as applicable. These records document key events in the supply chain, ensuring that essential information about components, assemblies, and other manufactured products is securely captured. A recorded traceability event establishes a traceability link.
- **Tracing and Retrieving Traceability Records:** The Meta-Framework enables stakeholders to trace back through the traceability records to construct a comprehensive traceability picture. This process allows for the retrieval of relevant supply chain event data and the provision of supporting information to verify the pedigree and provenance of components, assemblies, or other manufactured products.

In this section, sequence diagrams capture the Meta-Framework use cases as interactions between stakeholders and interfaces, illustrating the recording and retrieval of traceability records. 

A traceability chain is formed by linking traceability records across supply chain ecosystems, establishing an unbroken sequence of events. This ensures stakeholders can validate a product’s lineage from its initial creation (make) to its final deployment (employ). 

The following Figure maps thumbnails of the sequence diagrams to value and supply chain points.  The sequences are examples of how recording and retrieving traceability records may align with the progression of business interactions, moving products between providers and acquirers. In representing the traceability records sequentially, in the context of the overall supply chain, the diagrams anchor discrete instances of events to a linked status.

<div style="text-align: center;">

![An illustration of the Value and Supply Chain Traceability Events Across Ecosystems with call out boxes to representative sequence diagrams to show them in context.][figure11]

</div>

The following Figure provides examples that aid in the interpretation of the sequence diagrams that follow. Those examples include the actions written for an ecosystem from traceability events (e.g., make, assemble, ship, receive, employ) as examples for demonstrating traceability links, tracebacks, and traceback results. Ecosystem interfaces facilitate controlled access to trusted data repositories, ensuring that stakeholders can write and retrieve traceability records securely. The role of these interfaces in managing ecosystem interactions.

Three example ecosystem interfaces are also depicted for a microelectronics ecosystem, an operational technology ecosystem, and a critical infrastructure ecosystem. The actors are as follows:

* Microelectronics Manufacturer, designated as **ME-001**. This actor is a manufacturing concern and a stakeholder in the advantages of supply chain traceability.   
* Micro-electronics Ecosystem, designated as **ME-E**. This actor is responsible for providing an accessible interface to both members and non-members of its ecosystem.  
*	Operational Technology Manufacturer, designated as **OT-001**. This actor is a manufacturer specializing in the fabrication and assembly of operational technology. 
*	Operational Technology Ecosystem, designated as **OT-E**. This actor, like ME-E, is responsible for providing accessible interfaces to members and non-members of its ecosystem. 
*	Critical Infrastructure Acquirer, designated as **CI-001**. This actor is a provider and operator of a critical infrastructure service. 
*	Critical Infrastructure Ecosystem, designated as **CI-E**. As with ME-E and OT-E, this actor is responsible for providing accessible interfaces to members and nonmembers of its ecosystem.

<div style="text-align: center;">

![Legend for diagrams: Upper-left: A diagram containing: the write and link actions to an ecosystem, namely, Make, Assemble, Ship, Receive, and Employ; Uper-left: example traceability actions to an ecosystem, namely, Traceability Link, Trace Back, Trace Back Result. Bottom-center: Three example ecosystem interfaces are also depicted for a microelectronics ecosystem, an operational technology ecosystem, and a critical infrastructure ecosystem.][figure12]

</div>

As depicted in the sequence diagrams that follow, an ecosystem’s interface minimally addresses:

* Write requests for traceability event records from manufacturing and receiving actors and assign responsibility for these records reaching the trusted data repository and returning a traceability link.
* Traceback requests from acquiring actors and return of traceback results.

Each of the next sections provides a unified modeling language (UML) sequence diagram depicting each example actor’s interactions with an interface to read or write data in the interoperable ecosystems. The final two sequence diagrams depict the traceback invoked by the acquirer requesting the records that constitute linked traceability. The diagrams are as follows:

* Sequence Diagram 1: Manufacturer of Microelectronics Make Traceability Event
* Sequence Diagram 2: Operational Technology with Receive, Make, Assemble, and Ship Events
* Sequence Diagram 3: Critical Infrastructure Acquirer with Receive and Employ
* Sequence Diagram 4: Operational Technology with Traceback to ME
* Sequence Diagram 5: Critical Infrastructure Acquirer with Traceback to ME and OT

For this set of sequence diagrams, ecosystem interfaces provide indirect access to the trusted data repository; therefore, the trusted data repository is not explicitly depicted in the diagrams. Depiction, in this way, abstracts out ecosystem-specific choices for the trusted data repository. Additionally, the Critical Infrastructure Acquirer’s position and the Operational Technology Receiver’s position are chosen as examples of executing a traceback request. 

## Creating and Recording Traceability Data

The following sequence diagrams represent recording supply chain event data via traceability records. 

### Sequence Diagram 1: Manufacturer of Microelectronics Make Traceability Events

The following Figure illustrates a sequence of traceability events for ME-001. ME-001 is a member of ME-E, the ecosystem for microelectronics. In this sequence, a make event record contains the information that characterizes this make as a unique event. This includes multiple key-value pairs in accordance with the ecosystem’s data dictionary and optional supplemental links. At the establishment of the make event in the trusted data repository, the traceability link data is returned to ME-001, depicted by the dashed arrow indicating a return flow.

Likewise, a ship event is written, and its structure and data comply with the ecosystem data dictionary to describe the event, including other contents of the shipment beyond the product written in the make event depicted. In both cases, the traceability links capture the relationship between the make and ship events. This pattern is present for all writes of traceability event records, allowing trusted data repositories to support the traceability chain for the product.

At the completion of this sequence, ME-001 submitted a traceability event for producing a product and a traceability event for shipping the product, and the corresponding traceability links from the ecosystem interface (ME-E IF) were obtained. In the next sequence diagram, the receive event corresponding to the ship event concluding here begins the next series of writes.

<div style="text-align: center;">

![A unified modeling language (UML) sequence diagram showing Make events transmitted from Microelectronics manufacturer to Microelectronics Ecosystem with traceability links returned.][figure13]

</div>

### Sequence Diagram 2: Operational Tech with Receive, Make, Assemble, and Ship

The following Figure illustrates a manufacturing sequence in which an entity integrates a received product from another ecosystem with a locally produced component to create an assembled product. The resulting assembly is then prepared for shipment. This scenario is representative of a manufacturer producing an assembly that consists of:
*	A received product that was shipped from another ecosystem (e.g., a microchip).
*	A product manufactured internally by the current ecosystem (e.g., firmware or another physical component).

The sequence of events is as follows:
* **Receive Event:** This event establishes a link between the received product and its origin (ME-001’s ship event). The traceability link references the ship event from Sequence Diagram 1 above, allowing stakeholders to track the received product’s provenance. This receive event ensures that its origins remain verifiable when the product is later used in an assembly.
* **Make Event:** This event records the manufacture of a second product (e.g., firmware) by OT-001. Since this product is created within this ecosystem, it does not have a prior traceability link (as make events are originating events). However, it generates a traceability link so that it can be referenced in future supply chain activities.
* **Assemble Event:** This event documents the integration of both the received product and the internally manufactured product into a final assembly. The assemble record includes traceability links to the receive and make events, ensuring a verifiable relationship between the sourced and manufactured components. Since the received product already maintains a backward reference to its shipment event, this creates a complete traceability chain for the assembly, linking it to its components and their respective sources.
*	**Ship Event:** This event records the shipment of the completed assembly. The ship record includes traceability links to the assemble event (to show what was built and is being shipped) and the original receive and make events, indirectly linking back to the received product’s ship event.

<div style="text-align: center;">

![A unified modeling language (UML) sequence diagram depicting the transmission and return of traceability event types, each with a corresponding traceability link.  The exchanges occur between the Operational Technology manufacturer and the Operational Technology Ecosystem interface.][figure14]

</div>

### Sequence Diagram 3: Critical Infrastructure Acquirer with Receive and Employ

In the following Figure, Sequence Diagram 3 picks up from Diagram 2 by writing a receive to the ecosystem that CI-001 is a member of. As an acquiring entity, the critical infrastructure provider writes the receive and, upon deciding to employ the product in their environment, writes an employ. As in previous diagrams, each write is followed by a corresponding traceability link returned from their supporting ecosystem. 

>Note: Tapping into the traceability events to support the decision to install the received product is the subject of Sequence Diagram 5.

<div style="text-align: center;">

![A unified modeling language (UML) sequence diagram depicting the transmission of Receive and Employ events and corresponding returns of Traceability Links between a critical infrastructure provider and the critical infrastructure ecosystem.][figure15]

</div>

## Querying and Retrieving Traceability Records

During retrieval, a pattern for using the traceability links depicted in the Record Traceability Use Case comes into the sequence. The traceability links are used in the following way to retrieve the corresponding traceability records. These details are omitted from the sequence diagrams:
*	To retrieve the traceability record, an Internationalized Resource Identifier (IRI) such as a Uniform Resource Locator (URL) is used to access the interface.
*	The traceability link parameters are also stored in the traceability record and passed to the interface. The parameters uniquely identify the traceability record in the destination ecosystem's trusted data repository.
*	The implemented interface locates and returns the requested traceability record. 
*	The retrieved traceability record can then be hashed. That hash is compared to the stored hash in the traceability record to ensure data integrity from the time of original linking to the present time.
*	The retrieved traceability record can be used to further retrieve the next traceability record(s). A Traceability Record Set is a group of traceability records related through traceability links.

Two sequence diagrams illustrate, first, a simple retrieval involving one ecosystem and, second, a complicated retrieval involving two ecosystems. The number of ecosystems whose interfaces receive retrieval requests depends on the traceability links referenced and the traceability picture that following the links illuminates. In Sequence Diagram 4, the Operational Technology manufacturer, having received a shipment, inspected the contents and initiated a traceback. In Sequence Diagram 5, the critical infrastructure acquirer initiates the traceback at the example time of the decision to employ a received assembly. The traceback results are used in both cases to support decision-making about part or assembly integrity.

### Sequence Diagram 4: Operational Technology with Traceback to ME

The retrieval process follows a structured approach using traceability links to query trusted data repositories. Each retrieved record undergoes integrity verification using cryptographic hashing. 

Sequence Diagram 4 illustrates a traceback sequence supporting the acquirer’s decision to accept a received microelectronics product for future use in an assembly or otherwise. The acquiring operational technology manufacturer may be in the position of the earlier described activities: the need to validate purchased products’ IDs, components, and assemblies, including software when needed, or validate that purchased products are ethically sourced.

In this example, the operational technology manufacturer has received a shipment from a microelectronics supplier. Recall that in Sequence Diagram 2, the sequence begins with a receive event and a corresponding traceability link. As a matter of business practice, OT-001 may desire to validate the product’s source as a condition of accepting the shipment. OT-001 initiates a traceback via the microelectronics ecosystem interface and reviews the traceback result.

<div style="text-align: center;">

![This unified modeling language (UML) sequence diagram depicts trace back request from an Operational Technology manufacturer to its Microelectronics supplier via the ME-E IF ecosystem interface. The traceback results are shown as return messages.  Additionally, the returned Traceability Records are shown directed to a review  function.][figure16]

</div>

This UML sequence diagram depicts a traceback request from an operational technology manufacturer to its microelectronics supplier via a single ecosystem interface, namely ME-E IF. The traceback results are shown as return transmissions. Additionally, these returned results are directed to a review traceability records function.

### Sequence Diagram 5: Critical Infrastructure Acquirer with Traceback to ME and OT

Sequence Diagram 5 illustrates a traceback sequence supporting the acquirer’s decision to put a received product into service. The acquiring critical infrastructure provider may be in the position of either of the two earlier described activities: the need to validate purchased products’ IDs, components, and assemblies, including software, or the need to validate that purchased products are ethically sourced.

Actors in this sequence include two interfaces in recognition that for CI-001 to have a complete set of traceability events, traceback requests must be made to their suppliers. The ecosystem interfaces, OT-E IF and ME-E IF, will provide a traceback result. The parameters included in the traceback request enable queries of the indirectly accessed trusted data store via each ecosystem interface. The returned traceback results may be compiled in a linked user presentation to support validation efforts and decision-making about supply chain characteristics. Once compiled, the traceback results may be reviewed in a presentation style.

<div style="text-align: center;">

![This unified modeling language (UML) sequence diagram depicts traceback requests from a Critical Infrastructure provider and two ecosystem interfaces, namely, Operational Technology interface and Microelectronics Manufacturer interfaces.  The traceback results are shown as return messages.  Additionally, these returned results are shown directed to a compile Traceability Records function and a Review Traceability Records function.][figure17]

</div>

This sequence diagram illustrates performing successive traceback requests, compiling retrieved traceability records, and reviewing them for validation. Additionally, it allows for the possibility that ecosystems, whether through dedicated interfaces or external service offerings, may play a role in presenting traceability validation data to stakeholders.

## Sequence Diagram Summary
In summary, representative successions of traceability events (make, assemble, ship, receive, employ) are illustrated in Diagrams 1-3. Diagrams 4-5 depict reverse-constructing traceability events through traceability link requests, enabling validation activities.

The roles of multiple traceability ecosystems as trusted data repositories are highlighted through their externally accessible interfaces, demonstrating how traceability information is retrieved across ecosystems. While these five sequence diagrams illustrate fundamental interactions, a real-world supply chain would be significantly more complex. However, the traceability patterns captured here can scale efficiently across diverse supply chain scenarios.
Beyond validation, traceability records retrieved through these processes serve multiple supply chain use cases, including:

* Informing a Bill of Materials (BOM): Organizations can extract traceability records to construct or verify a comprehensive BOM, ensuring that sourced components align with traceability requirements from industry, standards, contracts, or applicable policies.
* Assisting in Fault Analysis and Root Cause Investigations: When a component failure or supply chain disruption occurs, traceability records provide historical insight into manufacturing, shipping, and assembly events. While insufficient for root cause analysis, this data significantly improves investigative accuracy.
* External Accountability and Compliance: Supply chain stakeholders may use traceability records to demonstrate supplier integrity and fulfillment of obligations related to product origin, material sourcing, or conformance with contract terms, industry standards, or applicable policies.
* Counterfeit Detection and Risk Mitigation: By following traceability links to their sources, organizations can identify discrepancies in supplier-provided data, reducing the risk of counterfeit or non-compliant materials entering critical supply chains.

These examples are not exhaustive, as traceability-enabled validation supports a wide range of operational, security, and assurance activities across the supply chain. The Meta-Framework is designed to benefit end users seeking product transparency, industry stakeholders focused on supply chain management, and ecosystems working to maintain integrity and accountability.

## Conclusion
This document outlines a possible technical structure. Serialization strategies and cryptographic validation mechanisms are described in [Technical Details and Governance](./technical-details-and-governance.md). Combined, these outline possible ways to implement traceability records within the Meta-Framework that warrant further study and experimentation. By using common traceability record structures and ensuring cryptographic integrity, the framework enables secure, interoperable, and verifiable traceability solutions across diverse supply chain ecosystems.


[figure01]: ../images/Appendix-Figure01.png "Figure 1. Overview Class Diagram for Traceability Record"
[figure02a]: ../images/Appendix-Figure02a.png "Figure 2. Traceability_Record Attribute Structure"
[figure02b]: ../images/Appendix-Figure02b.png "Figure 2. Traceability_Record Attribute Structure"
[figure03]: ../images/Appendix-Figure03.png "Figure 3. Key_Value_Pair Attribute Structure"
[figure04]: ../images/Appendix-Figure04.png "Figure 4. Traceability Link Attribute Structure"
[figure05]: ../images/Appendix-Figure05.png "Figure 5. Supplemental Link Attribute Structure"
[figure06]: ../images/Appendix-Figure06.png "Figure 6. Make Record Attribute Structure"
[figure07]: ../images/Appendix-Figure07.png "Figure 7. Assemble Record Attribute Structure"
[figure08]: ../images/Appendix-Figure08.png "Figure 8. Ship Record Attribute Structure"
[figure09]: ../images/Appendix-Figure09.png "Figure 9. Receive Record Attribute Structure"
[figure10]: ../images/Appendix-Figure10.png "Figure 10. Employ Record Attribute Structure"
[figure11]: ../images/Appendix-Figure11.png "Figure 11. Sequence Diagrams in the Context of Supply Chain Events"
[figure12]: ../images/Appendix-Figure12.png "Figure 12. Ecosystem Example Actions and Interfaces "
[figure13]: ../images/Appendix-Figure13.png "Figure 13. Manufacturer: Microelectronics ME-001 Writes Make and Ship Event Records"
[figure14]: ../images/Appendix-Figure14.png "Figure 14. Manufacturer: Operational Technology Writes Receive, Make, Assemble, and Ship Event Records"
[figure15]: ../images/Appendix-Figure15.png "Figure 15. Acquirer: Critical Infrastructure CI-001 Writes Receive and Employ Event Records"
[figure16]: ../images/Appendix-Figure16.png "Figure 16. Acquirer: Operational Technology Manufacturer Invokes Traceback"
[figure17]: ../images/Appendix-Figure17.png "Figure 17. Acquirer: Critical Infrastructure CI-001 Invokes Traceback"