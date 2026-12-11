        answers = await asyncio.gather(*(is_up(http, copy) for copy in self.addresses))
        self.set_ready([copy for copy, up in zip(self.addresses, answers) if up])
