import time

import ffi
import uctypes
import json
import array
import _thread

__version__ = '0.0.1'
__all__ = [
    'create', 'destroy', 'listen', 'send_message', 'send_dp_reply', 'wait_message'
]

__author__ = 'yinzh'

class DPClient:
    TYPE_MESSAGE = 0
    TYPE_REQUEST = 1
    TYPE_REPLY = 2

    def __init__(self, debug=False):
        self.__libdpclient = ffi.open("libdpclient_c_wrapper.so")
        print("libdpclient:", self.__libdpclient)

        self.__enable_debug = self.__libdpclient.func("v", "enable_debug", "i")

        # void *es_new(const char *name);
        self.__es_new = self.__libdpclient.func("p", "es_new", "s")

        # void *dp_new(void *p_es, const char *addr, int port, const char *name);
        self.__dp_new = self.__libdpclient.func("p", "dp_new", "psis")

        # void dp_destroy(void *p_dp_client);
        self.__dp_destroy = self.__libdpclient.func("v", "dp_destroy", "p")

        # int handle_dp_msg(void *p_dp_client, dp_msg_cb cb);
        self.__handle_dp_msg = self.__libdpclient.func("i", "handle_dp_msg", "pC")

        # int listen_message(void *p_dp_client, const char *method, uint32_t type);
        self.__listen_message = self.__libdpclient.func("i", "listen_message", "psi")

        # int send_dp_msg(void *p_dp_client, const char *method, uint32_t session_id, const char *data,
        # uint32_t data_size, char *res_buffer, uint32_t *res_buffer_size, uint32_t timeout);
        self.__send_dp_msg = self.__libdpclient.func("i", "send_dp_msg", "psisippi")

        # bool send_dp_reply(void *p_dp_client, void *p_dp_msg, const char *msg);
        self.__send_dp_reply = self.__libdpclient.func("i", "send_dp_reply", "pps")

        self.__dp = None

        self.__wait_done = False

        self.__wait_msg_lock = _thread.allocate_lock()

    def create(self, addr, port, name):
        es = self.__es_new("dp")
        self.__dp = self.__dp_new(es, addr, port, name)

    def destroy(self):
        self.__wait_done = True
        self.__wait_msg_lock.acquire()
        self.__dp_destroy(self.__dp)
        self.__wait_msg_lock.release()

    def listen(self, method, type, handler=None, internal_wait=False):
        self.__listen_message(self.__dp, method, type)
        self.__handler = handler
        self.__dp_msg_cb = ffi.callback("i", self.__on_dp_msg, "ppiss")
        self.__wait_done = False
        if internal_wait:
            _thread.start_new_thread(self.wait_message, ())

    def send_message(self, method, session_id, data, timeout):
        reply_buf = bytearray(64 * 1024)
        reply_size = array.array('I')
        reply_size.append(len(reply_buf))
        self.__send_dp_msg(self.__dp, method, session_id, data, len(data), reply_buf, reply_size, timeout)
        return reply_buf[:reply_size[0]].decode()

    def send_dp_reply(self, dp_msg, payload = ''):
        self.__send_dp_reply(self.__dp, dp_msg, payload)

    def wait_message(self, interval = 0.001):
        self.__wait_msg_lock.acquire()
        while not self.__wait_done:
            time.sleep(interval)
            self.__handle_dp_msg(self.__dp, self.__dp_msg_cb)
        self.__wait_msg_lock.release()

    def __on_dp_msg(self, dp_client, dp_msg, type, method, req_buffer):
        m = uctypes.bytes_at(method).decode()
        r = uctypes.bytes_at(req_buffer).decode()
        if self.__handler != None:
            self.__handler(self, dp_msg, type, m, r)

