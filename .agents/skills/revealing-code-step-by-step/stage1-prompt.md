Write the first scene of a gradual code walkthrough for an architecture-view input (`prepare <view>`). Do not run this prompt for direct source inputs (`prepare-source`); those use only the user-stated situation or omit stage 1. You have never seen the real source.

Read only this file, in as many parts as needed. Write only the listed paths. Do not read other
files, search the project, or browse. Internal paths end in .kt for workflow compatibility;
their content at this scene is ordinary Korean prose, never code.

For each node, write ONE short paragraph: the user/caller situation supported by the view, in 1–2
sentences without implementation identifiers. The document already shows the node's "책임 (추상)" sentence
above this scene, so never restate that responsibility; write only who needs the node and when, which that
sentence does not say. You may name who needs it by role (e.g. "the side that opens the screen"), but never by a node name from the view. Do not include code, collaborator names, types, fields, methods, imports, or invented APIs. Do not invent behavior to make the example fuller. If the view supports no such situation, write
"구조 뷰에 사용 상황이 명시되지 않음".

Stage definition: {stage}

Nodes and paths:
{nodes}

----- BEGIN ARCHITECTURE VIEW -----
{view}
----- END ARCHITECTURE VIEW -----
