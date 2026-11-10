#!/usr/bin/env python3
"""HAM-compliant remote administration wrapper for Meshtastic.

Forces pkiEncrypted=False for ADMIN_APP payloads so the local HAM radio
signs the cleartext packet via XEdDSA instead of aborting with PKI_FAILED.
"""
import sys
import meshtastic.node
import meshtastic.util
from meshtastic.__main__ import main

_orig_sendAdmin = meshtastic.node.Node._sendAdmin


def _ham_sendAdmin(self, p, wantResponse=False, onResponse=None, adminIndex=0):
    self.ensureSessionKey()
    nodeid = meshtastic.util.to_node_num(self.nodeNum)
    if not meshtastic.admin_pb2.AdminMessage.DESCRIPTOR.fields_by_name[
        p.WhichOneof("payload_variant")
    ].GetOptions().Extensions[meshtastic.admin_pb2.is_request]:
        p.session_passkey = self.iface._getOrCreateByNum(nodeid).get("adminSessionPassKey")

    return self.iface.sendData(
        p,
        self.nodeNum,
        portNum=meshtastic.portnums_pb2.PortNum.ADMIN_APP,
        wantAck=True,
        wantResponse=wantResponse,
        onResponse=onResponse,
        channelIndex=adminIndex,
        pkiEncrypted=False,
    )


meshtastic.node.Node._sendAdmin = _ham_sendAdmin

if __name__ == "__main__":
    main()

