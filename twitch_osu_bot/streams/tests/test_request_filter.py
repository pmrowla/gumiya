from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from django.test import SimpleTestCase
from gumiyabot.twitch import BaseTwitchPlugin
from ossapi.enums import RankStatus

from ...irc.twitch import GumiyaTwitchPlugin
from ..forms import BotOptionsForm
from ..models import BotOptions


class TestRequestFilter(SimpleTestCase):
    def test_settings_form(self):
        form = BotOptionsForm(
            data={
                "enabled": "1",
                "subs_only": "0",
                "beatmap_allowed_status": [RankStatus.RANKED.value],
                "beatmap_min_stars": "0",
                "beatmap_max_stars": "10",
                "ignored_request_users": "NowPlaying, @OtherBot",
            },
            instance=BotOptions(),
        )
        self.assertTrue(form.is_valid(), form.errors)
        options = form.save(commit=False)
        self.assertTrue(options.ignores_request_from("nowplaying"))
        self.assertTrue(options.ignores_request_from("OTHERBOT"))
        self.assertFalse(options.ignores_request_from("Other"))
        self.assertFalse(BotOptions().ignores_request_from("NowPlaying"))

    async def test_ignored_user_never_reaches_request_handler(self):
        plugin = GumiyaTwitchPlugin.__new__(GumiyaTwitchPlugin)
        target = SimpleNamespace(is_channel=True)
        plugin.twitch_ids = {str(target): 42}
        plugin.osu_nicks = {str(target): "player"}
        options = BotOptions()
        options.ignored_request_users = "other, @NowPlaying"
        with (
            patch.object(BotOptions.objects, "get", return_value=options),
            patch.object(
                BaseTwitchPlugin, "request_beatmap", new_callable=AsyncMock
            ) as request,
        ):
            await plugin.request_beatmap(
                mask=SimpleNamespace(nick="nowplaying"), target=target, data="map"
            )
            request.assert_not_awaited()
            await plugin.request_beatmap(
                mask=SimpleNamespace(nick="nowplaying2"), target=target, data="map"
            )
            request.assert_awaited_once()
