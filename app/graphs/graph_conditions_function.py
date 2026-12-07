from rag_project.app.schemas import ChatState, DocumentState


def status_load_pdf(state: DocumentState) -> DocumentState:
    """This node will select the next node of the graph"""
    if state['status_load_pdf']:
        return 'success'
    return 'failed'

def status_parsed_pdf(state: DocumentState) -> DocumentState:
    """This node will select the next node of the graph"""
    if state['status_prase_pdf']:
        return 'success'
    return 'failed'

def status_vector_store(state: DocumentState) -> DocumentState:
    """This node will select the next node of the graph"""
    if state['status_create_vector_store']:
        return 'success'
    return 'failed'

def status_retrieve(state: ChatState) -> ChatState:
    """This node will select the next node of the graph"""
    if state['status_retrieve']:
        return 'success'
    return 'failed'

def status_answer(state: ChatState) -> ChatState:
    """This node will select the next node of the graph"""
    if state['status_generate_answer']:
        return 'success'
    return 'failed'

